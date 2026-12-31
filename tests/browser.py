"""Run against a disposable stack only. Set REAL_MODEL=1 for the live demo."""

import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

real = os.getenv("REAL_MODEL") == "1"
home = Path(__file__).resolve().parents[1]
evidence = Path(os.environ.get("EVIDENCE_DIR", home / "test-results"))
evidence.mkdir(parents=True, exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1380, "height": 965}, locale="es-PE")
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto("http://127.0.0.1:3000")
    page.set_default_timeout(130000 if real else 14000)

    def click(name):
        page.get_by_role("button", name=name, exact=True).click()

    def login(user, password):
        page.get_by_label("Usuario").fill(user)
        page.get_by_label("Contraseña").fill(password)
        click("Ingresar")

    def capture(name):
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.mouse.move(1, 1)
        page.screenshot(path=evidence / (name + ".png"), full_page=True)

    def ask(question):
        page.get_by_label("Consulta", exact=True).fill(question)
        click("Enviar")
        page.get_by_text(question, exact=True).wait_for()
        return page.locator(".answer").inner_text()

    login("admin", "invalid-for-test")
    expect(page.get_by_role("alert")).to_be_visible()
    login("admin", os.environ.get("AIFLOW_ADMIN_PASSWORD", "ci-admin"))
    click("Documentos")
    if not real:
        expect(page.get_by_text("Simulador de pruebas")).to_be_visible()
    page.locator('input[type="file"]').set_input_files(
        str(home / "docs/examples/operaciones.txt")
    )
    page.get_by_text("operaciones.txt · 1 fragmento indexado").wait_for()
    question = (
        "¿A qué hora se concilian los pagos de Nébula? Responde en formato de 24 horas."
    )
    answer = ask(question)
    assert "18:30" in answer, answer
    expect(page.locator(".source").first).to_contain_text("Tesorería")
    capture("consulta")
    page.set_viewport_size({"width": 390, "height": 844})
    capture("movil")
    click("Cerrar sesión")
    login("analyst", os.environ.get("AIFLOW_ANALYST_PASSWORD", "ci-analyst"))
    click("Documentos")
    expect(page.get_by_label("Consulta", exact=True)).to_have_value("")
    expect(page.get_by_role("article")).to_have_count(0)
    expect(page.locator("input[type=file]")).to_have_count(0)
    assert "No encontré evidencia" in ask("¿Cuál es la capital de Francia?")
    expect(page.locator(".source")).to_have_count(0)
    click("Especialistas")
    page.locator("select").select_option("architecture")
    assert ask(
        "En una frase, ¿para qué sirve una cola de mensajes en una aplicación de pagos?"
    )
    page.set_viewport_size({"width": 1380, "height": 840})
    capture("especialista")
    click("Chat")
    assert ask("Responde con una sola palabra. ¿Cuánto es dos más dos?")
    click("Cerrar sesión")
    expect(page.get_by_label("Contraseña")).to_have_value("")
    assert not errors, errors
    print(
        "Browser OK: login, upload, RAG, source, desktop, mobile, logout, roles, abstention, agent, chat"
    )
    browser.close()
