from io import BytesIO

import openpyxl


def excel_ciclo():
    libro = openpyxl.Workbook()
    hoja = libro.active
    hoja.title = "Ciclo_VII"
    hoja.append(["DNI", "Nombre", "Matemáticas"])
    hoja.append([77777777, "Lucía Nueva Estudiante", 15])

    buffer = BytesIO()
    libro.save(buffer)
    return buffer.getvalue()


def archivo():
    return {"archivo": ("notas.xlsx", excel_ciclo(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}


async def test_acceso_admin_y_carga_de_excel(client):
    respuesta = await client.get("/api/admin/estado")
    assert respuesta.status_code == 200
    assert respuesta.json()["autenticado"] is False

    respuesta = await client.post("/api/admin/importar", files=archivo())
    assert respuesta.status_code == 401

    respuesta = await client.post(
        "/api/admin/login", json={"usuario": "admin", "password": "incorrecta"}
    )
    assert respuesta.status_code == 401
    assert respuesta.json()["tipo"] == "credenciales"

    respuesta = await client.post(
        "/api/admin/login", json={"usuario": "admin", "password": "clave-secreta"}
    )
    assert respuesta.status_code == 200
    assert respuesta.json()["autenticado"] is True
    assert client.cookies.get("sesion")

    respuesta = await client.get("/api/admin/estado")
    assert respuesta.json()["autenticado"] is True
    assert respuesta.json()["usuario"] == "admin"

    respuesta = await client.get("/api/admin/codigos")
    assert respuesta.status_code == 200
    visibles = respuesta.json()
    assert visibles["ok"] is True
    assert visibles["alumnos"] == 3
    assert {item["codigo"] for item in visibles["codigos"]} == {
        "1111",
        "2222",
        "3333",
    }

    respuesta = await client.post("/api/admin/importar", files=archivo())
    assert respuesta.status_code == 200
    resumen = respuesta.json()
    assert resumen["ok"] is True
    assert resumen["total_alumnos"] == 1
    assert resumen["ciclos"][0]["ciclo"] == "Ciclo VII"
    assert resumen["ciclos"][0]["codigos_nuevos"] == 1
    assert len(resumen["codigos"]) == 1

    codigo = resumen["codigos"][0]["codigo"]
    assert codigo.isdigit() and len(codigo) == 4

    respuesta = await client.post(
        "/api/consultar", json={"dni": "77777777", "codigo": codigo}
    )
    assert respuesta.status_code == 200
    assert respuesta.json()["alumno"] == "Lucía Nueva Estudiante"

    respuesta = await client.post("/api/admin/importar", files=archivo())
    assert respuesta.status_code == 200
    resumen = respuesta.json()
    assert resumen["ciclos"][0]["codigos_nuevos"] == 0
    assert resumen["ciclos"][0]["codigos_reutilizados"] == 1
    assert resumen["codigos"] == []

    respuesta = await client.post(
        "/api/consultar", json={"dni": "77777777", "codigo": codigo}
    )
    assert respuesta.status_code == 200

    respuesta = await client.post("/api/admin/renovar-codigos")
    assert respuesta.status_code == 200
    renovados = respuesta.json()
    assert renovados["ok"] is True
    assert renovados["alumnos"] == 4
    assert len(renovados["codigos"]) == 4
    assert all(len(item["codigo"]) == 4 for item in renovados["codigos"])

    respuesta = await client.get("/api/admin/codigos")
    assert respuesta.status_code == 200
    assert all(len(item["codigo"]) == 4 for item in respuesta.json()["codigos"])

    primero = renovados["codigos"][-1]
    respuesta = await client.post(
        "/api/consultar",
        json={"dni": primero["dni"], "codigo": primero["codigo"]},
    )
    assert respuesta.status_code == 200

    respuesta = await client.post(
        "/api/admin/password",
        json={"actual": "clave-secreta", "nueva": "nueva-clave-segura"},
    )
    assert respuesta.status_code == 200

    respuesta = await client.post("/api/admin/logout")
    assert respuesta.status_code == 200

    respuesta = await client.get("/api/admin/estado")
    assert respuesta.json()["autenticado"] is False
