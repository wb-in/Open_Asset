"""Proprietary HF_3d -> Open_Asset backup, HD projection, preview renderer & safe 24h cleanup.

Copyright (c) 2026 Tamal Mitra (tamalmitra1@gmail.com) — All Rights Reserved.
NOT open source. Stored privately inside wb-in/Open_Asset.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import sys
import subprocess
import time
from pathlib import Path

from render_preview import render_contact_sheet

SOURCE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
ENGINE_SUFFIXES = ("_sf3d", "_hunyuan", "_triposg")
SYMMETRIC_WEAPON_RE = re.compile(r"(^|_)(axe|battle_axe|sword|greatsword|katana|dagger|blade|hammer|warhammer|spear|mace|halberd|lance)(_|$)", re.I)


def asset_base_name(stem: str) -> str:
    base = stem
    for suf in ENGINE_SUFFIXES:
        if base.lower().endswith(suf):
            return base[: -len(suf)]
    return base


def default_mirror_back(base: str) -> bool:
    return bool(SYMMETRIC_WEAPON_RE.search(base))


def git_commit_epoch(repo_dir: Path, rel_path: str) -> float | None:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(repo_dir), "log", "-1", "--format=%ct", "--", rel_path],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        return float(out) if out else None
    except Exception:
        return None


def rebuild_catalog(vault_dir: Path) -> int:
    assets_dir = vault_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    catalog = []
    for folder in sorted(p for p in assets_dir.iterdir() if p.is_dir()):
        meta_path = folder / "metadata.json"
        if meta_path.exists():
            try:
                catalog.append(json.loads(meta_path.read_text(encoding="utf-8")))
            except Exception:
                pass
    payload = {
        "owner": "Tamal Mitra",
        "contact": "tamalmitra1@gmail.com",
        "license": "Proprietary — All Rights Reserved (NOT open source)",
        "updatedAtUtc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "totalAssets": len(catalog),
        "assets": catalog,
    }
    (assets_dir / "CATALOG.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return len(catalog)



SCRIPT_DIR = Path(__file__).resolve().parent
BLENDER_SCRIPT = Path(__file__).resolve().parent / "blender_polish.py"
PRIORITY_POLISH = (
    "goblin_king",
    "mmorpg_treasure_chest",
    "oak_tree",
    "mmorpg_runic_hammer",
    "mmorpg_battle_axe",
    "mmorpg_crystal_rock",
)


def _ensure_blender() -> tuple[str | None, str]:
    found = shutil.which("blender")
    if found:
        return found, "found"
    if shutil.which("apt-get") is None:
        return None, "blender missing and apt-get unavailable"
    try:
        import os
        env = dict(os.environ)
        env["DEBIAN_FRONTEND"] = "noninteractive"
        prefix = ["sudo"] if shutil.which("sudo") and os.geteuid() != 0 else []
        print("  [Blender] Installing headless Blender via apt-get...", flush=True)
        subprocess.check_call(prefix + ["apt-get", "update", "-qq"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.check_call(
            prefix + ["apt-get", "install", "-y", "-qq", "--no-install-recommends", "blender", "python3-numpy"],
            env=env,
            stdout=subprocess.DEVNULL,
        )
        found = shutil.which("blender")
        return (found, "installed") if found else (None, "blender binary missing after apt install")
    except Exception as exc:
        return None, f"install failed: {exc}"


def _try_blender_polish(
    in_glb: Path,
    out_glb: Path,
    max_tris: int = 15000,
    bake_ao: bool = True,
) -> tuple[bool, str, dict | None]:
    if not BLENDER_SCRIPT.exists():
        return False, "blender_polish.py missing", None
    blender_bin, msg = _ensure_blender()
    if not blender_bin:
        return False, f"Blender skipped ({msg})", None
    report_path = out_glb.parent / ".blender_report.json"
    try:
        cmd = [
            blender_bin,
            "--background",
            "--python-exit-code", "1",
            "--python", str(BLENDER_SCRIPT),
            "--",
            str(in_glb),
            str(out_glb),
            "--max-tris", str(max_tris),
            "--json-out", str(report_path),
        ]
        if not bake_ao:
            cmd.append("--no-ao")
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
        if res.returncode != 0 or not out_glb.exists():
            tail = (res.stderr or res.stdout or "").strip()[-240:]
            return False, f"Blender failed (code {res.returncode}): {tail}", None
        stats = json.loads(report_path.read_text(encoding="utf-8")) if report_path.exists() else None
        if report_path.exists():
            report_path.unlink()
        if stats:
            ao_tag = stats.get("aoStatus") or ("AO" if stats.get("aoBaked") else "no-AO")
            status = (
                f"Blender {stats['blenderVersion'].split()[0]} OK (v{stats.get('polishVersion', 3)}): "
                f"{stats['trisBefore']:,}->{stats['trisAfter']:,} tris, "
                f"shells={stats.get('shellsBefore', '?')}, "
                f"dropped={stats['removedIslands']} ({stats.get('droppedTris', 0)} tris), "
                f"{ao_tag}"
            )
        else:
            status = "Blender OK"
        return True, status, stats
    except Exception as exc:
        if report_path.exists():
            report_path.unlink()
        return False, f"Blender error: {exc}", None

GLTFPACK_URL = "https://github.com/zeux/meshoptimizer/releases/download/v1.3/gltfpack-ubuntu.zip"
GLTFPACK_CACHE = Path("/tmp/gltfpack_bin/gltfpack")


def _ensure_gltfpack() -> tuple[str | None, str]:
    found = shutil.which("gltfpack")
    if found:
        return found, "found"
    if GLTFPACK_CACHE.exists():
        return str(GLTFPACK_CACHE), "cached"
    try:
        import stat
        import urllib.request
        import zipfile

        GLTFPACK_CACHE.parent.mkdir(parents=True, exist_ok=True)
        zip_path = GLTFPACK_CACHE.parent / "gltfpack-ubuntu.zip"
        print("  [gltfpack] Downloading meshoptimizer gltfpack v1.3...", flush=True)
        urllib.request.urlretrieve(GLTFPACK_URL, zip_path)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(GLTFPACK_CACHE.parent)
        zip_path.unlink(missing_ok=True)
        if not GLTFPACK_CACHE.exists():
            return None, "gltfpack binary missing after unzip"
        GLTFPACK_CACHE.chmod(GLTFPACK_CACHE.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
        return str(GLTFPACK_CACHE), "downloaded"
    except Exception as exc:
        return None, f"download failed: {exc}"


def _try_gltfpack_compress(in_glb: Path, out_glb: Path) -> tuple[bool, str, dict | None]:
    gp, msg = _ensure_gltfpack()
    if not gp:
        return False, f"gltfpack skipped ({msg})", None
    try:
        cmd = [
            gp,
            "-i", str(in_glb),
            "-o", str(out_glb),
            "-cc",
            "-tw",
            "-tq", "color", "8",
            "-tq", "normal", "10",
            "-kn",
            "-km",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        if res.returncode != 0 or not out_glb.exists():
            tail = (res.stderr or res.stdout or "").strip()[-200:]
            return False, f"gltfpack failed (code {res.returncode}): {tail}", None
        in_b = in_glb.stat().st_size
        out_b = out_glb.stat().st_size
        ratio = (in_b / out_b) if out_b > 0 else 1.0
        stats = {
            "version": "1.3",
            "flags": "-cc -tw -tq color 8 -tq normal 10 -kn -km",
            "inputBytes": in_b,
            "bytes": out_b,
            "ratio": round(ratio, 2),
        }
        return True, f"gltfpack OK: {in_b//1024}KB -> {out_b//1024}KB ({ratio:.1f}x smaller)", stats
    except Exception as exc:
        return False, f"gltfpack error: {exc}", None


def _ensure_hd_deps() -> tuple[bool, str]:
    missing = []
    for mod, pkg in (("cv2", "opencv-python-headless"), ("trimesh", "trimesh")):
        try:
            __import__(mod)
        except Exception:
            missing.append(pkg)
    if not missing:
        return True, "ok"
    try:
        import sys
        print(f"  [HD] Installing runtime deps: {', '.join(missing)}", flush=True)
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--quiet", *missing],
            stdout=subprocess.DEVNULL,
        )
        return True, "installed"
    except Exception as exc:
        return False, f"pip install failed: {exc}"



def _try_multiview_hd(
    sf3d_glb: Path,
    src_path: Path,
    views_dir: Path,
    views_debug: Path,
    out_glb: Path,
    compare_jpg: Path,
    tex_size: int = 1024,
) -> tuple[bool, bool, str, dict | None]:
    """If src_path is a 4x2 orthographic turnaround sheet, split & project all 6 views.

    Returns: (is_sheet, ok, status_msg, multiview_stats)
    """
    ok_deps, dep_msg = _ensure_hd_deps()
    if not ok_deps:
        return False, False, f"HD deps missing ({dep_msg})", None
    try:
        sys.path.insert(0, str(SCRIPT_DIR))
        import split_turnaround as st
        split_res = st.detect_and_split(src_path, views_dir, out_size=768, debug_out=views_debug)
        if not split_res.get("isSheet"):
            return False, False, split_res.get("reason", "not a turnaround sheet"), None
        import project_multiview as pm
        mv_res = pm.process_multiview(
            sf3d_glb,
            views_dir,
            out_glb,
            tex_size=tex_size,
            compare_out=compare_jpg,
        )
        mv_res["splitViews"] = sorted(split_res.get("views", {}).keys())
        return True, bool(mv_res.get("ok")), str(mv_res.get("status", "multiview done")), mv_res
    except Exception as exc:
        return False, False, f"multiview error: {exc}", None


def _try_project_hd(raw_sf3d: Path, source_file: Path, hd_out: Path, compare_out: Path, mirror: bool, tex_size: int) -> tuple[bool, str]:
    ok_deps, dep_msg = _ensure_hd_deps()
    if not ok_deps:
        return False, f"HD projection skipped ({dep_msg})"
    try:
        from project_texture import process as project_process
    except Exception as exc:
        return False, f"HD projection skipped (import failed: {exc})"
    try:
        info, row = project_process(
            str(raw_sf3d),
            str(source_file),
            str(hd_out),
            mirror=mirror,
            tex_size=tex_size,
            compare_out=str(compare_out),
        )
        ok = row is not None and hd_out.exists()
        return ok, info
    except Exception as exc:
        return False, f"HD projection error: {exc}"


def backup_from_factory(
    factory_dir: Path,
    vault_dir: Path,
    render_missing: bool = True,
    project_hd: bool = False,
    hd_tex_size: int = 1024,
    polish_blender: bool = False,
    blender_max_tris: int = 15000,
    blender_limit: int = 6,
    bake_ao: bool = True,
    compress_mobile: bool = True,
) -> dict[str, dict]:
    inp_dir = factory_dir / "input"
    dl_dir = factory_dir / "download"
    assets_dir = vault_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    sources: dict[str, Path] = {}
    if inp_dir.exists():
        for p in sorted(inp_dir.iterdir()):
            if p.is_file() and p.suffix.lower() in SOURCE_EXTS:
                sources[p.stem.lower()] = p

    glbs_by_base: dict[str, list[Path]] = {}
    if dl_dir.exists():
        for p in sorted(dl_dir.glob("*.glb")):
            base = asset_base_name(p.stem).lower()
            glbs_by_base.setdefault(base, []).append(p)

    prio_map = {k: i for i, k in enumerate(PRIORITY_POLISH)}
    all_bases = sorted(set(sources.keys()) | set(glbs_by_base.keys()), key=lambda b: (prio_map.get(b, 999), b))
    blender_runs = 0
    archived: dict[str, dict] = {}

    for base in all_bases:
        glbs = glbs_by_base.get(base, [])
        src = sources.get(base)
        if not glbs and not src:
            continue
        folder = assets_dir / base
        folder.mkdir(parents=True, exist_ok=True)
        meta_file = folder / "metadata.json"
        meta = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.exists() else {}
        models_meta = meta.get("models", {})
        saved_src = meta.get("sourceFile")
        src_copied = False
        if src is not None:
            dest_src = folder / f"source{src.suffix.lower()}"
            if not dest_src.exists() or dest_src.stat().st_size != src.stat().st_size:
                shutil.copy2(src, dest_src)
                src_copied = True
            saved_src = dest_src.name

        best_raw_glb = None
        sf3d_glb = None
        needs_preview = False
        sf3d_updated = False
        for g in glbs:
            dest_g = folder / g.name
            copied = False
            if not dest_g.exists() or dest_g.stat().st_size != g.stat().st_size:
                shutil.copy2(g, dest_g)
                copied = True
            engine = "SF3D" if g.stem.lower().endswith("_sf3d") else "TripoSR"
            models_meta[g.name] = {
                "filename": g.name,
                "engine": engine,
                "sizeBytes": dest_g.stat().st_size,
            }
            if copied:
                needs_preview = True
            if engine == "SF3D":
                sf3d_glb = dest_g
                if copied:
                    sf3d_updated = True
            if best_raw_glb is None or engine == "SF3D":
                best_raw_glb = dest_g

        mirror_back = bool(meta["mirrorBack"]) if "mirrorBack" in meta else default_mirror_back(base)
        hd_file_name = meta.get("hdModel")
        hd_compare_name = meta.get("hdCompareFile")
        hd_status = meta.get("hdStatus")
        hd_glb_path = (folder / f"{sf3d_glb.stem}_hd.glb") if sf3d_glb is not None else None
        hd_compare_path = folder / "hd_compare.jpg"
        src_path = (folder / saved_src) if saved_src else None

        views_dir = folder / "views"
        views_debug_path = folder / "views_split.jpg"
        is_turnaround = bool(meta.get("isTurnaroundSheet"))
        mv_stats = meta.get("multiViewStats")
        if (
            project_hd
            and sf3d_glb is not None
            and src_path is not None
            and src_path.exists()
            and hd_glb_path is not None
            and (sf3d_updated or src_copied or not hd_glb_path.exists())
        ):
            is_sheet, mv_ok, mv_msg, mv_info = _try_multiview_hd(
                sf3d_glb, src_path, views_dir, views_debug_path, hd_glb_path, hd_compare_path, hd_tex_size
            )
            if is_sheet:
                is_turnaround = True
                mv_stats = mv_info
                ok, msg = mv_ok, mv_msg
                print(f"  [MultiView HD] {base}: {msg}", flush=True)
            else:
                print(f"  [HD] Projecting {base} (mirror={mirror_back}, tex={hd_tex_size})...", flush=True)
                ok, msg = _try_project_hd(sf3d_glb, src_path, hd_glb_path, hd_compare_path, mirror_back, hd_tex_size)
                print(f"  [HD] {base}: {msg}", flush=True)
            hd_status = msg
            if ok:
                hd_file_name = hd_glb_path.name
                hd_compare_name = hd_compare_path.name if hd_compare_path.exists() else None
                models_meta[hd_glb_path.name] = {
                    "filename": hd_glb_path.name,
                    "engine": "SF3D_MULTIVIEW_HD" if is_sheet else "SF3D_HD",
                    "sizeBytes": hd_glb_path.stat().st_size,
                    "mirrorBack": False if is_sheet else mirror_back,
                    "texSize": hd_tex_size,
                }
                needs_preview = True

        game_file_name = meta.get("gameModel")
        blender_status = meta.get("blenderStatus")
        blender_stats = meta.get("blenderStats")
        game_glb_path = (folder / f"{sf3d_glb.stem}_game.glb") if sf3d_glb is not None else None
        blender_src = hd_glb_path if (hd_glb_path is not None and hd_glb_path.exists()) else sf3d_glb
        blender_needed = (
            polish_blender
            and blender_src is not None
            and blender_src.exists()
            and game_glb_path is not None
            and (
                sf3d_updated
                or src_copied
                or not game_glb_path.exists()
                or not (blender_stats or {}).get('uvSafe')
                or int((blender_stats or {}).get('polishVersion') or 0) < 3
            )
        )
        if blender_needed and (blender_limit <= 0 or blender_runs < blender_limit or sf3d_updated):
            print(f"  [Blender] Polishing {base} (max_tris={blender_max_tris})...", flush=True)
            b_ok, b_msg, b_stats = _try_blender_polish(blender_src, game_glb_path, max_tris=blender_max_tris, bake_ao=bake_ao)
            blender_runs += 1
            blender_status = b_msg
            blender_stats = b_stats
            print(f"  [Blender] {base}: {b_msg}", flush=True)
            if b_ok:
                game_file_name = game_glb_path.name
                models_meta[game_glb_path.name] = {
                    "filename": game_glb_path.name,
                    "engine": "SF3D_GAME",
                    "sizeBytes": game_glb_path.stat().st_size,
                    "vertices": (b_stats or {}).get("vertsAfter"),
                    "triangles": (b_stats or {}).get("trisAfter"),
                }
                needs_preview = True

        mobile_file_name = meta.get("mobileModel")
        gltfpack_status = meta.get("gltfpackStatus")
        gltfpack_stats = meta.get("gltfpackStats")
        mobile_glb_path = (folder / f"{sf3d_glb.stem}_mobile.glb") if sf3d_glb is not None else None
        mobile_needed = (
            compress_mobile
            and game_glb_path is not None
            and game_glb_path.exists()
            and mobile_glb_path is not None
            and (needs_preview or not mobile_glb_path.exists())
        )
        if mobile_needed:
            gp_ok, gp_msg, gp_stats = _try_gltfpack_compress(game_glb_path, mobile_glb_path)
            gltfpack_status = gp_msg
            gltfpack_stats = gp_stats
            print(f"  [gltfpack] {base}: {gp_msg}", flush=True)
            if gp_ok:
                mobile_file_name = mobile_glb_path.name
                models_meta[mobile_glb_path.name] = {
                    "filename": mobile_glb_path.name,
                    "engine": "SF3D_MOBILE",
                    "sizeBytes": mobile_glb_path.stat().st_size,
                    "vertices": (blender_stats or {}).get("vertsAfter"),
                    "triangles": (blender_stats or {}).get("trisAfter"),
                    "ratio": (gp_stats or {}).get("ratio"),
                }

        preview_target = (
            game_glb_path
            if (game_glb_path is not None and game_glb_path.exists())
            else (hd_glb_path if (hd_glb_path is not None and hd_glb_path.exists()) else best_raw_glb)
        )
        preview_file = folder / "preview.jpg"
        preview_stats = meta.get("previewStats")
        if render_missing and preview_target is not None and (needs_preview or not preview_file.exists()):
            preview_stats = render_contact_sheet(preview_target, preview_file, title=base)
            if preview_target.name in models_meta:
                models_meta[preview_target.name].update(
                    {"vertices": preview_stats["vertices"], "triangles": preview_stats["triangles"]}
                )

        meta = {
            "id": base,
            "name": base,
            "owner": "Tamal Mitra",
            "copyright": "Copyright (c) 2026 Tamal Mitra — All Rights Reserved",
            "mirrorBack": mirror_back,
            "sourceFile": saved_src,
            "previewFile": "preview.jpg" if preview_file.exists() else None,
            "hdModel": hd_file_name if (hd_glb_path is not None and hd_glb_path.exists()) else None,
            "hdCompareFile": hd_compare_name if hd_compare_path.exists() else None,
            "hdStatus": hd_status,
            "isTurnaroundSheet": is_turnaround,
            "viewsSplitFile": views_debug_path.name if views_debug_path.exists() else None,
            "multiViewStats": mv_stats,
            "gameModel": game_file_name if (game_glb_path is not None and game_glb_path.exists()) else None,
            "blenderStatus": blender_status,
            "blenderStats": blender_stats,
            "mobileModel": mobile_file_name if (mobile_glb_path is not None and mobile_glb_path.exists()) else None,
            "gltfpackStatus": gltfpack_status,
            "gltfpackStats": gltfpack_stats,
            "previewStats": preview_stats,
            "models": models_meta,
            "lastSyncedUtc": dt.datetime.now(dt.timezone.utc).isoformat(),
        }
        meta_file.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        archived[base] = meta

    total = rebuild_catalog(vault_dir)
    print(f"Vault synced: {len(archived)} active asset folder(s), catalog total = {total}")
    return archived


def _is_verified_in_vault(vault_dir: Path, base: str, rel_file: Path, kind: str) -> bool:
    folder = vault_dir / "assets" / base
    if not folder.is_dir():
        return False
    if kind == "glb":
        copy = folder / rel_file.name
        return copy.exists() and copy.stat().st_size == rel_file.stat().st_size
    copy = folder / f"source{rel_file.suffix.lower()}"
    return copy.exists() and copy.stat().st_size == rel_file.stat().st_size


def cleanup_factory_older_than(
    factory_dir: Path,
    vault_dir: Path,
    min_age_hours: float = 24.0,
) -> list[str]:
    """Delete ONLY files >= min_age_hours old AND byte-size verified in Open_Asset."""
    now = time.time()
    cutoff = min_age_hours * 3600.0
    removed: list[str] = []
    dl_dir = factory_dir / "download"
    inp_dir = factory_dir / "input"
    if dl_dir.exists():
        for g in sorted(dl_dir.glob("*.glb")):
            base = asset_base_name(g.stem).lower()
            ts = git_commit_epoch(factory_dir, f"download/{g.name}")
            if ts is None:
                print(f"  [keep] download/{g.name} (unable to verify commit age)")
                continue
            age_s = now - ts
            if age_s < cutoff:
                print(f"  [keep] download/{g.name} (age {age_s / 3600:.1f}h < {min_age_hours:.0f}h)")
                continue
            if not _is_verified_in_vault(vault_dir, base, g, "glb"):
                print(f"  [SAFEGUARD] download/{g.name} NOT verified in vault — refusing to delete!")
                continue
            g.unlink()
            removed.append(f"download/{g.name}")
            print(f"  [cleared] download/{g.name} (verified in Open_Asset/assets/{base}/)")
    remaining_bases = {asset_base_name(p.stem).lower() for p in dl_dir.glob("*.glb")} if dl_dir.exists() else set()
    if inp_dir.exists():
        for s in sorted(inp_dir.iterdir()):
            if not s.is_file() or s.suffix.lower() not in SOURCE_EXTS:
                continue
            base = s.stem.lower()
            if base in remaining_bases:
                print(f"  [keep] input/{s.name} (still has active GLB in download/)")
                continue
            ts = git_commit_epoch(factory_dir, f"input/{s.name}")
            if ts is None:
                print(f"  [keep] input/{s.name} (unable to verify commit age)")
                continue
            age_s = now - ts
            if age_s < cutoff:
                print(f"  [keep] input/{s.name} (age {age_s / 3600:.1f}h < {min_age_hours:.0f}h)")
                continue
            if not _is_verified_in_vault(vault_dir, base, s, "source"):
                print(f"  [SAFEGUARD] input/{s.name} NOT verified in vault — refusing to delete!")
                continue
            s.unlink()
            removed.append(f"input/{s.name}")
            print(f"  [cleared] input/{s.name} (verified in Open_Asset/assets/{base}/)")
    return removed


def sync_factory_models_json(factory_dir: Path, repo_slug: str = "wb-in/HF_3d") -> None:
    dl = factory_dir / "download"
    inp = factory_dir / "input"
    dl.mkdir(parents=True, exist_ok=True)
    thumbs = (
        {
            p.stem.lower(): p.name
            for p in inp.iterdir()
            if p.is_file() and p.suffix.lower() in SOURCE_EXTS
        }
        if inp.exists()
        else {}
    )
    models = []
    for p in sorted(dl.glob("*.glb")):
        lower = p.stem.lower()
        engine = "SF3D" if lower.endswith("_sf3d") else ("Hunyuan3D" if "hunyuan" in lower else ("TripoSG" if "triposg" in lower else "TripoSR"))
        base = asset_base_name(p.stem)
        thumb = thumbs.get(base.lower())
        models.append(
            {
                "id": p.name,
                "filename": p.name,
                "name": base,
                "engine": engine,
                "sizeBytes": p.stat().st_size,
                "updatedAt": None,
                "modelUrl": f"download/{p.name}",
                "fallbackUrl": f"https://raw.githubusercontent.com/{repo_slug}/main/download/{p.name}",
                "downloadUrl": f"https://raw.githubusercontent.com/{repo_slug}/main/download/{p.name}",
                "thumbUrl": f"input/{thumb}" if thumb else None,
                "thumbFallbackUrl": f"https://raw.githubusercontent.com/{repo_slug}/main/input/{thumb}" if thumb else None,
                "githubUrl": f"https://github.com/{repo_slug}/blob/main/download/{p.name}",
            }
        )
    (dl / "models.json").write_text(
        json.dumps({"repoUrl": f"https://github.com/{repo_slug}", "models": models}, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--factory-dir", type=Path, required=True)
    ap.add_argument("--vault-dir", type=Path, required=True)
    ap.add_argument("--cleanup", action="store_true")
    ap.add_argument("--min-age-hours", type=float, default=24.0)
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--no-hd", action="store_true", help="Disable automatic HD source projection on SF3D GLBs")
    ap.add_argument("--project-hd", action="store_true", help="Enable HD projection (default: on)")
    ap.add_argument("--hd-tex-size", type=int, default=1024, choices=[512, 1024, 2048])
    ap.add_argument("--no-blender", action="store_true", help="Disable automatic Blender mesh polish")
    ap.add_argument("--blender-max-tris", type=int, default=15000)
    ap.add_argument("--blender-limit", type=int, default=6, help="Max backlog models to polish per CI run (0 = all)")
    ap.add_argument("--no-ao", action="store_true", help="Disable Blender Ambient Occlusion baking")
    ap.add_argument("--no-gltfpack", action="store_true", help="Disable gltfpack mobile GLB compression")
    args = ap.parse_args()
    backup_from_factory(
        args.factory_dir,
        args.vault_dir,
        render_missing=not args.no_render,
        project_hd=not args.no_hd,
        hd_tex_size=args.hd_tex_size,
        polish_blender=not args.no_blender,
        blender_max_tris=args.blender_max_tris,
        blender_limit=args.blender_limit,
        bake_ao=not args.no_ao,
        compress_mobile=not args.no_gltfpack,
    )
    if args.cleanup:
        removed = cleanup_factory_older_than(args.factory_dir, args.vault_dir, args.min_age_hours)
        if removed:
            sync_factory_models_json(args.factory_dir)
            print(f"Safely cleared {len(removed)} verified file(s) from factory repo.")
        else:
            print("No files eligible for safe 24h cleanup right now.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
