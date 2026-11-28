#!/usr/bin/env python3
"""Stage immutable Muse podcast artifacts from existing Focu deliveries."""
import argparse
from datetime import date
import hashlib
from html.parser import HTMLParser
import io
import json
import os
from pathlib import Path
import re
import shutil
import struct
import sys
import tempfile
from editorial import editorial, compose_article_with_openai, markdown_from_html
from cover_art import procedural_cover_png, candidate_source_image, fetch_source_cover, generate_ai_cover
from focu.media_integrity import inspect_mp3, transcode_ios_cbr, MediaIntegrityError
from focu.audience import load_profile, calibration, mismatch_report, detect_domain
from focu.briefing import find_boilerplate
from focu.briefing import dangling_visual_refs

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def episode_date(folder_name):
    match = re.search(r"(?:^|[-_])([0-9]{8})$", folder_name)
    if not match:
        return ""
    raw = match.group(1)
    try:
        return date(int(raw[:4]), int(raw[4:6]), int(raw[6:8])).isoformat()
    except ValueError:
        return ""

# Issue #49 (visual-summary-format v2026-11-28.1): a delivery may declare a
# first-class explainer body via content.json "body_format": "explainer_html".
# The explainer is one self-contained, script-free HTML file (spec §2.8):
# inline CSS only, charts pre-rendered, no external loads of any kind. The
# size cap mirrors the existing 1 MB article caps.
EXPLAINER_MAX_BYTES = 1_000_000
# Spec §3: the cover copy that enters a bundle is at most 2048 px on the
# long edge; bundles are immutable snapshots.
COVER_MAX_LONG_EDGE = 2048

# Elements that load a subresource or a nested document by existing.
_EXPLAINER_FORBIDDEN_TAGS = {"script", "base", "link", "iframe", "frame",
                             "frameset", "object", "embed"}
# Attributes that make the browser fetch a URL. "href" is handled separately:
# on <a> it is a citation the reader chooses to click; anywhere else it loads.
_EXPLAINER_LOAD_ATTRS = {"src", "poster", "data", "background", "action",
                         "formaction", "xlink:href"}

class _ExplainerAudit(HTMLParser):
    """Collect self-containment violations in an explainer HTML page."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.violations = []
        self._in_style = False

    def _check_url(self, where, value):
        v = (value or "").strip()
        if not v or v.startswith("#") or v.lower().startswith("data:"):
            return
        self.violations.append(where + " loads " + v[:80])

    def _check_css(self, css):
        for match in re.finditer(
                r"url\(\s*(['\"]?)(.*?)\1\s*\)|@import\s+(['\"])(.*?)\3",
                css, re.I | re.S):
            self._check_url("CSS", match.group(2) or match.group(4))

    def handle_starttag(self, tag, attrs):
        if tag in _EXPLAINER_FORBIDDEN_TAGS:
            self.violations.append("<" + tag + "> element")
        if tag == "style":
            self._in_style = True
        attr = dict(attrs)
        if tag == "meta" and (attr.get("http-equiv") or "").lower() == "refresh":
            self.violations.append("<meta> refresh")
        for name, value in attrs:
            if name in _EXPLAINER_LOAD_ATTRS or (name == "href" and tag != "a"):
                self._check_url("<" + tag + " " + name + ">", value)
            elif name == "srcset":
                for candidate in (value or "").split(","):
                    candidate = candidate.strip()
                    if candidate:
                        self._check_url("<" + tag + " srcset>",
                                         candidate.split(" ")[0])
            elif name == "style":
                self._check_css(value or "")

    def handle_endtag(self, tag):
        if tag == "style":
            self._in_style = False

    def handle_data(self, data):
        if self._in_style:
            self._check_css(data)

def explainer_html_violations(html_text):
    """Reasons an explainer page is not self-contained ([] means it is)."""
    audit = _ExplainerAudit()
    audit.feed(html_text)
    audit.close()
    return audit.violations

def _image_dimensions(path):
    """(width, height) for PNG/JPEG/WebP via stdlib header parsing, else None."""
    try:
        with path.open("rb") as stream:
            magic = stream.read(32)
            if len(magic) >= 24 and magic[:8] == b"\x89PNG\r\n\x1a\n":
                return struct.unpack(">II", magic[16:24])
            if len(magic) >= 30 and magic[:4] == b"RIFF" and magic[8:12] == b"WEBP":
                chunk = magic[12:16]
                if chunk == b"VP8X":
                    return (int.from_bytes(magic[24:27], "little") + 1,
                            int.from_bytes(magic[27:30], "little") + 1)
                if chunk == b"VP8L":
                    bits = int.from_bytes(magic[21:25], "little")
                    return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
                if chunk == b"VP8 ":
                    return (int.from_bytes(magic[26:28], "little") & 0x3FFF,
                            int.from_bytes(magic[28:30], "little") & 0x3FFF)
                return None
            if len(magic) >= 2 and magic[:2] == b"\xff\xd8":
                stream.seek(2)
                while True:
                    byte = stream.read(1)
                    if not byte:
                        return None
                    if byte != b"\xff":
                        continue
                    marker = stream.read(1)
                    while marker == b"\xff":
                        marker = stream.read(1)
                    if not marker:
                        return None
                    code = marker[0]
                    if code == 0x01 or 0xD0 <= code <= 0xD9:
                        continue
                    raw = stream.read(2)
                    if len(raw) < 2:
                        return None
                    length = struct.unpack(">H", raw)[0]
                    if code in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                                0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                        data = stream.read(5)
                        if len(data) < 5:
                            return None
                        height, width = struct.unpack(">HH", data[1:5])
                        return width, height
                    stream.seek(max(length - 2, 0), 1)
    except (OSError, struct.error):
        return None
    return None

def guard_supplied_cover(path):
    """Enforce the spec §3 bundle-copy size cap on a supplied cover.

    Returns a warning string when the cap could not be enforced, else None.
    Oversized covers are downscaled in place when Pillow is available.
    Without it the original bytes are kept and the caller records the
    warning: a fat cover never fails an otherwise valid bundle (the
    briefing's poster step is fail-soft by the same principle), and the
    build report carries the warning so the lapse stays auditable. The
    spec's operational rule still obliges producers to export the bundle
    copy at <= 2048 px. Covers whose dimensions cannot be parsed are left
    untouched, exactly as before.
    """
    dims = _image_dimensions(path)
    if not dims:
        return None
    width, height = dims
    if max(width, height) <= COVER_MAX_LONG_EDGE:
        return None
    try:
        from PIL import Image
    except ImportError:
        return ("supplied cover is %dx%d, over the %dpx long-edge cap "
                "(visual-summary-format §3); kept undownscaled because "
                "Pillow is unavailable" % (width, height, COVER_MAX_LONG_EDGE))
    with Image.open(path) as image:
        image.load()
        image_format = image.format
        image.thumbnail((COVER_MAX_LONG_EDGE, COVER_MAX_LONG_EDGE))
        if image_format == "JPEG" and image.mode not in ("RGB", "L", "CMYK"):
            image = image.convert("RGB")
        buffer = io.BytesIO()
        image.save(buffer, format=image_format)
    path.write_bytes(buffer.getvalue())
    return None

def build(deliveries, output, template, limit, *, fetch_source_covers=False, generate_ai_covers=False, generate_editorial=False, requests=None, verify_audio=False, ios_compatible_audio=False):
    if ios_compatible_audio and not verify_audio:
        raise ValueError("iOS-compatible encoding requires strict audio audit")
    if not 1 <= limit <= 1000:
        raise ValueError("limit must be between 1 and 1000")
    if not deliveries.is_dir() or not template.is_file():
        raise ValueError("delivery root or HTML template missing")
    deliveries = deliveries.resolve()
    output = output.resolve()
    if output == deliveries or deliveries in output.parents:
        raise ValueError("output must be outside the source deliveries")
    if (generate_ai_covers or generate_editorial) and not os.environ.get("OPENAI_API_KEY"):
        raise ValueError("OPENAI_API_KEY required for opt-in editorial or image generation")
    episodes = []
    for folder in deliveries.iterdir():
        if not folder.is_dir() or folder.is_symlink():
            continue
        audio_path = folder / "podcast.mp3"
        audio = audio_path if audio_path.is_file() and not audio_path.is_symlink() and audio_path.stat().st_size else None
        article_paths = [folder / name for name in ("article.md", "research.md", "article.html")]
        has_article = any(p.is_file() and not p.is_symlink() and p.stat().st_size for p in article_paths)
        if not audio and not has_article:
            continue
        title = folder.name.replace("-", " ")
        report = folder / "research.md"
        if report.is_file():
            for line in report.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.startswith("# "):
                    title = line[2:].strip() or title
                    break
        episodes.append((folder.name, title, audio, folder, episode_date(folder.name)))
    episodes.sort(key=lambda ep: (bool(ep[4]), ep[4], ep[0]), reverse=True)
    episodes = episodes[:limit]
    if not episodes:
        raise ValueError("no nonempty podcast or article deliveries found")
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".focu-publish-", dir=output.parent))
    try:
        assets = stage / "assets"
        (assets / "audio").mkdir(parents=True)
        (assets / "covers").mkdir()
        (assets / "articles").mkdir()
        manifest = []
        checksums = {}
        warnings = []
        audio_audit = {}
        audio_transforms = {}
        for episode_id, title, audio, folder, published_date in episodes:
            safe_id = hashlib.sha256(episode_id.encode()).hexdigest()[:16]
            item = {"id": episode_id, "title": title, "date": published_date, "source": "Focu"}
            if audio:
                if verify_audio:
                    try:
                        audit = inspect_mp3(audio)
                    except MediaIntegrityError as exc:
                        raise ValueError(f"Audio validation failed for {episode_id}: {exc}") from exc
                    audio_audit[episode_id] = audit
                target = assets / "audio" / (safe_id + ".mp3")
                original_hash = sha256(audio)
                if ios_compatible_audio:
                    try:
                        converted = transcode_ios_cbr(audio, target)
                    except MediaIntegrityError as exc:
                        raise ValueError(f"iOS CBR audio validation failed for {episode_id}: {exc}") from exc
                    audio_audit[episode_id] = converted["published_audit"]
                    audio_transforms[episode_id] = {
                        "profile": converted["profile"],
                        "source_sha256": original_hash,
                        "published_sha256": sha256(target),
                        "source_decoded_duration_seconds":
                            converted["source_audit"]["decoded_duration_seconds"],
                        "published_decoded_duration_seconds":
                            converted["published_audit"]["decoded_duration_seconds"],
                    }
                else:
                    shutil.copyfile(audio, target)
                    if sha256(target) != original_hash:
                        raise RuntimeError("audio checksum mismatch: " + episode_id)
                item["audio_url"] = "assets/audio/" + target.name
                checksums[item["audio_url"]] = sha256(target)
            for ext in ("jpg", "jpeg", "png", "webp"):
                cover = folder / ("cover." + ext)
                if cover.is_file() and not cover.is_symlink() and cover.stat().st_size:
                    cover_target = assets / "covers" / (safe_id + "." + ext)
                    shutil.copyfile(cover, cover_target)
                    cover_warning = guard_supplied_cover(cover_target)
                    if cover_warning:
                        warnings.append(episode_id + ": " + cover_warning)
                    item["cover_url"] = "assets/covers/" + cover_target.name
                    checksums[item["cover_url"]] = sha256(cover_target)
                    break
            meta_path = folder / "content.json"
            metadata = {}
            if meta_path.is_file():
                metadata = json.loads(meta_path.read_text(encoding="utf-8"))
                if not isinstance(metadata, dict):
                    raise ValueError("content.json must be an object")
            # Issue #49 delivery signals (visual-summary-format §4): both are
            # opt-in and fail closed on unknown values, like origin/mode.
            body_format = metadata.get("body_format")
            if body_format is not None and body_format != "explainer_html":
                raise ValueError("Unknown body_format: " + str(body_format))
            cover_kind = metadata.get("cover_kind")
            if cover_kind is not None and cover_kind != "poster":
                raise ValueError("Unknown cover_kind: " + str(cover_kind))
            content_origin = metadata.get("origin") or "registered_source"
            if content_origin not in ("registered_source", "user_initiated", "daily_compilation"):
                raise ValueError("Unknown content origin: " + str(content_origin))
            mode = metadata.get("podcast_mode")
            if mode is None:
                mode = "none" if content_origin == "user_initiated" else "daily_compilation"
            if mode not in ("none", "single", "daily_compilation"):
                raise ValueError("Invalid podcast_mode: " + str(mode))
            if content_origin == "user_initiated" and mode == "daily_compilation":
                raise ValueError("User research must not enter daily compilation")
            if content_origin != "user_initiated" and mode == "single":
                raise ValueError("Standalone audio only belongs to user-initiated research")
            if mode == "none" and audio:
                raise ValueError("podcast_mode=none item has a stray MP3: " + episode_id)
            if (content_origin == "registered_source" and audio
                    and metadata.get("podcast_mode") == "daily_compilation"
                    and not metadata.get("covered_content_ids")):
                raise ValueError("Registered-source article cannot receive its own daily podcast")
            if content_origin == "user_initiated":
                item["source"] = "Your research"
            # Sweep N2: when a delivery records its source's name
            # (content.json source_name), pass it through so cards and
            # bylines can name the actual source — triage by source is
            # impossible while every registered item is labelled "Focu".
            # Purely additive: the name must be plain text (a URL or any
            # non-string value is ignored), and when it is absent the
            # item keeps exactly the source label it carries today.
            recorded_name = metadata.get("source_name")
            if (isinstance(recorded_name, str) and recorded_name.strip()
                    and "http" not in recorded_name.lower()
                    and "://" not in recorded_name):
                item["source"] = recorded_name.strip()
            item["origin"] = content_origin
            item["podcast_mode"] = mode
            if metadata.get("podcast_requested_at"):
                item["podcast_requested_at"] = metadata["podcast_requested_at"]
            covered = metadata.get("covered_content_ids", [])
            if not isinstance(covered, list) or not all(isinstance(x, str) and x for x in covered):
                raise ValueError("covered_content_ids must be a list of content IDs")
            if covered and (content_origin != "daily_compilation"
                            or mode != "daily_compilation"):
                raise ValueError("Only a compiled daily briefing may cover individual items")
            # The text report must remain publishable when audio/script QC
            # blocks a bad MP3. No audio format or Listen is invented.
            if covered:
                item["covered_content_ids"] = covered
            # The compression ladder's top rung: when the delivery itself
            # records where the item came from (content.json source_url,
            # carried by registered-source deliveries), pass it through so
            # the reader can offer the original. Purely additive and
            # data-driven — a missing or non-HTTP(S) value emits nothing,
            # never an invented URL, and items without one are unchanged.
            origin_url = metadata.get("source_url")
            if isinstance(origin_url, str) and origin_url.strip().lower().startswith(("http://", "https://")):
                item["original_url"] = origin_url.strip()
            # Markdown is the canonical reading format; never evaluate untrusted HTML
            # inside the reader WebView. Existing article.html remains a legacy asset.
            # The one exception is the validated explainer body (issue #49): a
            # script-free, self-contained page the reader shows in a sandboxed
            # iframe, published under formats.explainer below — the markdown
            # twin stays canonical and remains the permanent fallback.
            markdown_path = folder / "article.md"
            if not markdown_path.is_file() or markdown_path.is_symlink():
                markdown_path = folder / "research.md"
            markdown = ""
            markdown_from_file = False
            if markdown_path.is_file() and not markdown_path.is_symlink():
                if markdown_path.stat().st_size > 1_000_000:
                    raise ValueError("Article source exceeds 1 MB: " + episode_id)
                markdown = markdown_path.read_text(encoding="utf-8", errors="replace")
                markdown_from_file = bool(markdown)
            # Legacy HTML-only content can also be read in the native article
            # reader, without opening an untrusted HTML file in a new tab.
            legacy_html = folder / "article.html"
            if not markdown and legacy_html.is_file() and not legacy_html.is_symlink():
                if legacy_html.stat().st_size > 1_000_000:
                    raise ValueError("Legacy HTML article exceeds 1 MB: " + episode_id)
                markdown = markdown_from_html(legacy_html.read_text(encoding="utf-8", errors="replace"))
            # Fail closed: a daily briefing article must never carry
            # press-release boilerplate (prospectus retrieval instructions,
            # contact blocks, securities-law disclaimers). Script QC applies
            # the same detector; this is the article-side gate (style
            # v2026-11-10.2, issue code boilerplate_contamination).
            if content_origin == "daily_compilation" and markdown:
                hits = find_boilerplate(markdown)
                if hits:
                    raise ValueError(
                        "Boilerplate contamination in daily briefing article "
                        + episode_id + ": " + json.dumps(hits[:5]))
            # Curated article.md wins. Otherwise an explicit opt-in may turn
            # research into original article prose, with a keyed local cache.
            if (generate_editorial and markdown and markdown_path.name == "research.md"):
                model = "gpt-4.1-mini"
                profile = load_profile()
                audience = calibration(metadata.get("audience_domain") or detect_domain(markdown), profile)
                digest = hashlib.sha256((model + "\n" + profile["profile_sha256"] +
                                        "\n" + audience["domain"] + "\n" + markdown).encode()).hexdigest()[:20]
                cache = output.parent / ".focu-editorial-cache"
                cache.mkdir(parents=True, exist_ok=True)
                cached = cache / (safe_id + "-" + digest + ".json")
                try:
                    if cached.is_file():
                        generated = json.loads(cached.read_text(encoding="utf-8"))
                    else:
                        generated = compose_article_with_openai(
                            markdown, api_key=os.environ["OPENAI_API_KEY"], model=model,
                            audience_domain=metadata.get("audience_domain") or detect_domain(markdown))
                        pending = cache / ("." + cached.name + ".tmp")
                        pending.write_text(json.dumps(generated, ensure_ascii=False), encoding="utf-8")
                        os.replace(pending, cached)
                    if not isinstance(generated.get("article_markdown"), str):
                        raise ValueError("Invalid editorial cache")
                    markdown = generated["article_markdown"]
                    metadata = {**generated, **metadata}
                except (OSError, ValueError, RuntimeError, KeyError) as exc:
                    warnings.append(episode_id + ": editorial generation unavailable: " + type(exc).__name__)
            # Article and spoken QC share the same missing-visual rule. A
            # daily article never includes source figures unless the publisher
            # deliberately embeds them; for this static reader, reject pointers.
            if content_origin == "daily_compilation":
                refs = dangling_visual_refs(markdown)
                if refs:
                    raise ValueError("Daily briefing contains dangling visual references: " +
                                     ", ".join(refs))
            info = editorial(markdown, metadata)
            profile = calibration(metadata.get("audience_domain") or detect_domain(markdown))
            item["audience_profile_version"] = profile["profile_version"]
            item["audience_profile_sha256"] = profile["profile_sha256"]
            item["audience_domain"] = profile["domain"]
            item["audience_level"] = profile["level"]
            if markdown:
                item["audience_qc"] = mismatch_report(markdown, metadata.get("audience_domain") or detect_domain(markdown))
            if markdown:
                item["title"] = info["title"]
                item["summary"] = info["summary"]
                if info.get("gist"):
                    item["gist"] = info["gist"]
                item["article_blocks"] = info["article_blocks"]
                item["reading_minutes"] = info["reading_minutes"]
            else:
                if isinstance(metadata.get("title"), str) and metadata["title"].strip():
                    item["title"] = metadata["title"].strip()
                if isinstance(metadata.get("summary"), str):
                    item["summary"] = metadata["summary"].strip()
                if info.get("gist"):
                    item["gist"] = info["gist"]
            formats = {"audio": {"path": item["audio_url"], "mime_type": "audio/mpeg"}} if audio else {}
            if audio and episode_id in audio_audit:
                formats["audio"]["duration_seconds"] = audio_audit[episode_id]["decoded_duration_seconds"]
            legacy_article = folder / "article.html"
            if body_format == "explainer_html":
                # Issue #49: the delivery's article.html is a first-class
                # explainer body. Validate it fail-closed (self-contained,
                # script-free, size cap, markdown twin mandatory per spec
                # §4) and publish it under its own format entry — never the
                # legacy slot; the markdown stays formats.article.
                if not legacy_article.is_file() or legacy_article.is_symlink():
                    raise ValueError(
                        "body_format=explainer_html requires article.html: " + episode_id)
                if not markdown_from_file:
                    raise ValueError(
                        "body_format=explainer_html requires article.md "
                        "(the permanent fallback): " + episode_id)
                if legacy_article.stat().st_size > EXPLAINER_MAX_BYTES:
                    raise ValueError("Explainer HTML exceeds 1 MB: " + episode_id)
                violations = explainer_html_violations(
                    legacy_article.read_text(encoding="utf-8", errors="replace"))
                if violations:
                    raise ValueError(
                        "Explainer HTML is not self-contained for " + episode_id
                        + ": " + "; ".join(violations[:5]))
                explainer_target = assets / "articles" / (safe_id + "-explainer.html")
                shutil.copyfile(legacy_article, explainer_target)
                explainer_path = "assets/articles/" + explainer_target.name
                formats["explainer"] = {"path": explainer_path, "mime_type": "text/html"}
                checksums[explainer_path] = sha256(explainer_target)
                article_target = assets / "articles" / (safe_id + ".md")
                article_target.write_text(markdown, encoding="utf-8")
                article_path = "assets/articles/" + article_target.name
                formats["article"] = {"path": article_path, "mime_type": "text/markdown"}
                checksums[article_path] = sha256(article_target)
            elif legacy_article.is_file() and not legacy_article.is_symlink():
                article_target = assets / "articles" / (safe_id + ".html")
                shutil.copyfile(legacy_article, article_target)
                article_path = "assets/articles/" + article_target.name
                formats["article"] = {"path": article_path, "mime_type": "text/html"}
                checksums[article_path] = sha256(article_target)
            elif markdown:
                article_target = assets / "articles" / (safe_id + ".md")
                article_target.write_text(markdown, encoding="utf-8")
                article_path = "assets/articles/" + article_target.name
                formats["article"] = {"path": article_path, "mime_type": "text/markdown"}
                checksums[article_path] = sha256(article_target)
            # A real supplied image wins. Fetch public source URLs only with opt-in.
            origin = "source" if item.get("cover_url") else None
            if origin == "source" and cover_kind == "poster":
                # Issue #49: a poster cover (visual-summary-format §3) is a
                # summary graphic produced for the item, not a fetched source
                # image — record it under its own origin label.
                origin = "poster"
            source_url = candidate_source_image(metadata)
            if not item.get("cover_url") and fetch_source_covers and source_url:
                try:
                    with tempfile.TemporaryDirectory(prefix=".source-cover-", dir=stage) as source_stage:
                        downloaded = fetch_source_cover(source_url, source_stage)
                        suffix = downloaded.suffix.lower()
                        dest = assets / "covers" / (safe_id + suffix)
                        shutil.copyfile(downloaded, dest)
                    item["cover_url"] = "assets/covers/" + dest.name
                    checksums[item["cover_url"]] = sha256(dest)
                    origin = "source"
                except (OSError, ValueError, RuntimeError) as exc:
                    warnings.append(episode_id + ": source image unavailable: " + str(exc))
            if not item.get("cover_url") and generate_ai_covers:
                try:
                    cache = output.parent / ".focu-generated-covers"
                    cache.mkdir(parents=True, exist_ok=True)
                    cached = cache / (safe_id + ".png")
                    if cached.is_file():
                        png = cached.read_bytes()
                    else:
                        png = generate_ai_cover(item["title"], item.get("summary", ""),
                                                api_key=os.environ["OPENAI_API_KEY"])
                        cached.write_bytes(png)
                    dest = assets / "covers" / (safe_id + ".png")
                    dest.write_bytes(png)
                    item["cover_url"] = "assets/covers/" + dest.name
                    checksums[item["cover_url"]] = sha256(dest)
                    origin = "ai_generated"
                except (OSError, ValueError, RuntimeError) as exc:
                    warnings.append(episode_id + ": AI cover generation unavailable: " + str(exc))
            if not item.get("cover_url"):
                # Every article gets a cover (P2-4): a deterministic
                # procedural PNG in the house style (docs/cover-style.md)
                # — soft abstract shapes, warm palette, subtle grain, no
                # text, no faces, never bait. Origin "procedural_art" is
                # shown by the reader; the retired "offline_art" SVG
                # placeholders in older bundles stay hidden, as before.
                dest = assets / "covers" / (safe_id + ".png")
                dest.write_bytes(procedural_cover_png(item["title"], item.get("summary", "")))
                item["cover_url"] = "assets/covers/" + dest.name
                checksums[item["cover_url"]] = sha256(dest)
                origin = "procedural_art"
            stable_id = metadata.get("content_id", episode_id)
            if not isinstance(stable_id, str) or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.:-]{0,119}", stable_id):
                raise ValueError("Invalid content_id for " + episode_id)
            item["content_id"] = stable_id
            meta_date = metadata.get("published_at")
            if isinstance(meta_date, str):
                try:
                    date.fromisoformat(meta_date)
                except ValueError:
                    meta_date = None
            else:
                meta_date = None
            item["published_at"] = meta_date or published_date or None
            item["formats"] = formats
            item["cover"] = {"path": item["cover_url"], "origin": origin}
            if origin == "source" and source_url:
                item["cover"]["source_url"] = source_url
            manifest.append(item)
        # Daily compilations link readable registered-source and user-requested
        # articles. Coverage never authorizes per-item MP3 generation.
        compilations = {}
        for item in manifest:
            if item["origin"] != "daily_compilation":
                continue
            if not item.get("covered_content_ids"):
                raise ValueError("Daily compilation must list covered_content_ids")
            if "article" not in item["formats"] and "audio" not in item["formats"]:
                raise ValueError("Daily compilation requires a real article or QC-approved audio")
            day = item.get("published_at") or item.get("date")
            if not day:
                raise ValueError("Daily compilation is missing its publication date")
            if day in compilations:
                raise ValueError("Multiple daily compilations for " + day)
            compilations[day] = item["content_id"]
        seen_ids = set()
        for item in manifest:
            if item["content_id"] in seen_ids:
                raise ValueError("Duplicate canonical content ID: " + item["content_id"])
            seen_ids.add(item["content_id"])
        for item in manifest:
            refs = item.get("covered_content_ids", [])
            if len(refs) != len(set(refs)):
                raise ValueError("Duplicate daily coverage IDs")
            for ref in refs:
                other = next((x for x in manifest if x["content_id"] == ref), None)
                if not other:
                    raise ValueError("Daily compilation references missing content: " + ref)
                allowed_source = (other["origin"] == "registered_source" and
                                  other["podcast_mode"] == "daily_compilation")
                allowed_research = (other["origin"] == "user_initiated" and
                                    other["podcast_mode"] in ("none", "single"))
                if not (allowed_source or allowed_research):
                    raise ValueError("Daily briefing coverage must reference a readable source or on-demand article")
                if "article" not in other["formats"]:
                    raise ValueError("Every covered item must have an individual readable article")
        pending = []
        if requests is not None:
            request_path = Path(requests)
            if not request_path.is_file() or request_path.is_symlink():
                raise ValueError("Research requests export is missing or unsafe")
            data = json.loads(request_path.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or not isinstance(data.get("requests"), list):
                raise ValueError("Expected research request export")
            published_ids = {item["content_id"] for item in manifest}
            seen = set()
            for task in data["requests"][:500]:
                if not isinstance(task, dict):
                    continue
                identifier = task.get("intent_id")
                status = task.get("status")
                if (not isinstance(identifier, str) or not re.fullmatch(r"int_[a-f0-9]{32}", identifier)
                        or status not in {"queued", "researching", "completed", "failed"}
                        or identifier in seen or identifier in published_ids):
                    continue
                seen.add(identifier)
                pending.append({"intent_id": identifier, "status": status,
                                "title": str(task.get("title") or "Untitled research")[:160],
                                "created_at": str(task.get("created_at") or "")[:40],
                                "error": str(task.get("error") or "")[:180] if status == "failed" else None})
                if len(pending) == 100:
                    break
        payload = {"schema_version": 1, "items": manifest,
                   "episodes": [x for x in manifest if x.get("audio_url")],
                   "research_requests": pending}
        (assets / "episodes.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        html = template.read_text(encoding="utf-8")
        marker = '<script id="embedded-episodes" type="application/json">'
        if marker not in html:
            raise ValueError("template missing embedded manifest marker")
        start = html.index(marker) + len(marker)
        end = html.index("</script>", start)
        embedded = json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c")
        (stage / "index.html").write_text(html[:start] + embedded + html[end:], encoding="utf-8")
        (stage / "build-report.json").write_text(json.dumps({"item_count": len(manifest), "episode_count": sum(1 for x in manifest if x.get("audio_url")), "sha256": checksums, "audio_audit": audio_audit, "audio_transforms": audio_transforms, "warnings": warnings, "mode": "immutable-muse-snapshot"}, indent=2) + "\n", encoding="utf-8")
        if output.exists():
            raise FileExistsError("output exists; choose a new versioned directory: " + str(output))
        os.replace(stage, output)
        return len(manifest)
    finally:
        if stage.exists():
            shutil.rmtree(stage)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--deliveries", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--template", type=Path, default=Path(__file__).with_name("index.html"))
    p.add_argument("--limit", type=int, default=15)
    p.add_argument("--skip-audio-audit", action="store_true", help="Unsafe: bypass actual MP3 decode/duration check for test fixtures only")
    p.add_argument("--ios-compatible-audio", action="store_true",
                   help="For Muse iOS acceptance: transcode MP3 to audited 128k CBR while retaining original deliveries")
    p.add_argument("--requests", type=Path, help="Optional private focu request-export JSON snapshot")
    p.add_argument("--fetch-source-covers", action="store_true", help="Opt in to downloading public HTTPS source images")
    p.add_argument("--generate-ai-covers", action="store_true", help="Opt in to paid OpenAI image generation, using OPENAI_API_KEY")
    p.add_argument("--generate-editorial", action="store_true", help="Opt in to paid AI blog article writing, using OPENAI_API_KEY")
    a = p.parse_args()
    try:
        count = build(a.deliveries, a.output, a.template, a.limit, fetch_source_covers=a.fetch_source_covers, generate_ai_covers=a.generate_ai_covers, generate_editorial=a.generate_editorial, requests=a.requests, verify_audio=not a.skip_audio_audit, ios_compatible_audio=a.ios_compatible_audio)
        print(f"Built {count} content items at {a.output}")
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"Publish failed: {exc}", file=sys.stderr)
        sys.exit(1)
