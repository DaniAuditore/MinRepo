from pytest_bdd import given, scenarios, then, when

from tests.identity_support import (
    COOKIE,
    MUTATION,
    bootstrap,
    browser,
    create_account,
    identity_db,
    login,
)

__all__ = ["browser", "identity_db"]

scenarios("../features/identity.feature")


@given("que D1 es la única cuenta activa de Dirección", target_fixture="director")
def sole_director(identity_db, browser):
    account = bootstrap(identity_db)
    assert login(browser, "D1").status_code == 200
    second = create_account(browser, "D2", "Dirección")
    assert second.status_code == 201
    assert (
        browser.post(
            f"/api/accounts/{second.json()['id']}/deactivate", headers=MUTATION
        ).status_code
        == 200
    )
    return account


@when("D1 intenta desactivar su cuenta", target_fixture="deactivation")
def attempt_deactivation(browser, director):
    return browser.post(f"/api/accounts/{director.id}/deactivate", headers=MUTATION)


@then("la operación es rechazada")
def rejected(deactivation):
    assert deactivation.status_code == 409


@then("D1 permanece activa con rol Dirección")
def check_director(browser):
    response = browser.get("/api/auth/me")
    assert response.status_code == 200
    account = response.json()
    assert (account["identifier"], account["active"], account["role"]) == (
        "D1",
        True,
        "Dirección",
    )


@given("que F1 inició sesión con credenciales válidas")
def staff_session(identity_db, browser):
    bootstrap(identity_db)
    assert login(browser, "D1").status_code == 200
    assert create_account(browser, "F1", "Funcionario").status_code == 201
    assert login(browser, "F1").status_code == 200


@when("F1 consulta su sesión y cierra sesión", target_fixture="old_token")
def consult_and_close(browser):
    response = browser.get("/api/auth/me")
    assert response.status_code == 200
    assert response.json()["identifier"] == "F1"
    token = browser.cookies[COOKIE]
    assert browser.post("/api/auth/logout", headers=MUTATION).status_code == 204
    return token


@then("la sesión anterior de F1 ya no permite una consulta protegida")
def reject_closed_session(browser, old_token):
    response = browser.get("/api/auth/me", headers={"Cookie": f"{COOKIE}={old_token}"})
    assert response.status_code == 401
