from app.main import app
from app.seguridad import limpiar_intentos


async def consultar(client, dni, codigo):
    return await client.post("/api/consultar", json={"dni": dni, "codigo": codigo})


async def test_health(client):
    respuesta = await client.get("/api/health")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"status": "ok"}


async def test_alumno_aprobado(client):
    respuesta = await consultar(client, "12345678", "1111")

    assert respuesta.status_code == 200
    data = respuesta.json()
    assert data["ok"] is True
    assert data["dni"] == "12345678"
    assert data["alumno"] == "Ana María Rojas Paredes"
    assert data["ciclo"] == "I Ciclo"
    assert [curso["nota"] for curso in data["cursos"]] == [14, 16, 13]
    assert all(curso["estado"] for curso in data["cursos"])
    assert data["promedio"] == 14
    assert data["estado"] is True


async def test_alumno_desaprobado(client):
    respuesta = await consultar(client, "45678912", "2222")

    assert respuesta.status_code == 200
    data = respuesta.json()
    assert data["promedio"] == 11
    assert data["estado"] is False
    assert data["cursos"][-1]["estado"] is False


async def test_notas_faltantes_cuentan_como_cero(client):
    respuesta = await consultar(client, "99887766", "3333")
    data = respuesta.json()

    assert [curso["nota"] for curso in data["cursos"]] == [17, 0, 0]
    assert data["promedio"] == 6
    assert data["estado"] is False


async def test_codigo_incorrecto(client):
    respuesta = await consultar(client, "12345678", "9999")

    assert respuesta.status_code == 401
    data = respuesta.json()
    assert data["ok"] is False
    assert data["tipo"] == "codigo"
    assert data["mensaje"] == "Código incorrecto."


async def test_dni_no_encontrado_mantiene_mensaje_antiguo(client):
    respuesta = await consultar(client, "00000000", "1111")

    assert respuesta.status_code == 200
    data = respuesta.json()
    assert data["ok"] is False
    assert data["tipo"] == "no_encontrado"
    assert data["mensaje"] == (
        "No se encontró ningún alumno con ese DNI. "
        "Comuníquese con los administradores para ser registrado."
    )


async def test_dni_invalido(client):
    for dni in ("abc", "1234567", "123456789", "12abc456"):
        respuesta = await consultar(client, dni, "1111")

        assert respuesta.status_code == 400
        data = respuesta.json()
        assert data["ok"] is False
        assert data["tipo"] == "validacion"
        assert "8 dígitos" in data["mensaje"]


async def test_codigo_invalido(client):
    for codigo in ("1", "123", "12345", "abc", "12a4"):
        respuesta = await consultar(client, "12345678", codigo)

        assert respuesta.status_code == 400
        data = respuesta.json()
        assert data["tipo"] == "validacion"
        assert "4 dígitos" in data["mensaje"]


async def test_bloqueo_temporal(client):
    clave = ("consulta", "testclient", "45678912")

    for _ in range(4):
        respuesta = await consultar(client, "45678912", "9999")
        assert respuesta.status_code == 401

    respuesta = await consultar(client, "45678912", "9999")
    assert respuesta.status_code == 429
    assert respuesta.json()["tipo"] == "intentos"

    limpiar_intentos(clave)


async def test_endpoint_anterior_ya_no_expone_notas(client):
    respuesta = await client.get("/api/alumnos/12345678")
    assert respuesta.status_code == 404


async def test_ruta_inexistente(client):
    respuesta = await client.get("/api/no-existe")

    assert respuesta.status_code == 404
    data = respuesta.json()
    assert data["ok"] is False
    assert data["tipo"] == "no_encontrado"


async def test_error_interno_esta_normalizado(client):
    @app.get("/api/_fallo_provocado")
    async def fallo_provocado():
        raise RuntimeError("fallo provocado")

    respuesta = await client.get("/api/_fallo_provocado")

    assert respuesta.status_code == 500
    data = respuesta.json()
    assert data["ok"] is False
    assert data["tipo"] == "servidor"
    assert "detalle" not in data
