"""Captura la interfaz de SonarQube local con Chromium y una sesión autorizada."""

import argparse
import getpass
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode

from playwright.sync_api import sync_playwright

HOST = "http://127.0.0.1:9000"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--project", default="PSMR-FORO")
    parser.add_argument("--issues", nargs="*", default=[], metavar="H01=ISSUE")
    parser.add_argument("--mode", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    password = os.environ.get("SONAR_UI_PASSWORD") or getpass.getpass(
        "Contraseña de SonarQube: "
    )
    pages = []
    if not args.issues:
        pages.append(
            (
                "dashboard",
                "/dashboard?" + urlencode({"id": args.project}),
                "Overall Code",
            )
        )
    if args.mode:
        pages.append(
            ("modo-interfaz", "/admin/settings?category=mode", "Standard Experience")
        )
    for item in args.issues:
        label, issue = item.split("=", 1)
        if label not in {"H01", "H02", "H03"}:
            parser.error("Use H01, H02 o H03 como etiqueta de captura")
        query = urlencode({"id": args.project, "issues": issue, "open": issue})
        pages.append((label, f"/project/issues?{query}", None))

    records = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(
            viewport={"width": 1440, "height": 920}, device_scale_factor=1
        )
        response = page.request.post(
            f"{HOST}/api/authentication/login",
            form={
                "login": os.environ.get("SONAR_UI_LOGIN", "admin"),
                "password": password,
            },
        )
        if not response.ok:
            raise RuntimeError(f"Inicio de sesión rechazado ({response.status})")
        for label, url, visible_text in pages:
            page.goto(HOST + url)
            page.wait_for_load_state("networkidle")
            if visible_text:
                page.get_by_text(visible_text, exact=False).first.wait_for(
                    timeout=12000
                )
            if label == "dashboard":
                page.get_by_text("Overall Code", exact=True).click()
                page.get_by_text("Code Smells", exact=True).first.wait_for()
            dismiss = page.get_by_role("button", name="Dismiss", exact=True)
            if dismiss.is_visible():
                dismiss.first.click()
            if "/project/issues?" in url:
                page.get_by_text("Where is the issue?", exact=True).first.wait_for(
                    timeout=12000
                )
            path = args.output / f"{label}.png"
            page.screenshot(path=path, full_page=True, animations="disabled")
            records.append(
                {
                    "archivo": path.name,
                    "url": page.url,
                    "capturadoUtc": datetime.now(UTC).isoformat(),
                    "navegador": f"Chromium {browser.version}",
                }
            )
            print(path)
    (args.output / "capturas.json").write_text(
        json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
