import test from "node:test";
import assert from "node:assert/strict";

import {
  limitarCodigo,
  limitarDni,
  validarCodigo,
  validarDni,
} from "./validacion.js";

test("acepta un DNI de 8 dígitos con espacios", () => {
  assert.deepEqual(validarDni("  76716873  "), {
    valido: true,
    dni: "76716873",
  });
});

test("rechaza campo vacío", () => {
  const resultado = validarDni("   ");
  assert.equal(resultado.valido, false);
  assert.match(resultado.mensaje, /Ingrese el DNI/);
});

test("rechaza menos de 8 dígitos indicando cuántos faltan", () => {
  const resultado = validarDni("12345");
  assert.equal(resultado.valido, false);
  assert.match(resultado.mensaje, /Faltan 3/);
});

test("limita la entrada a 8 caracteres y marca el exceso", () => {
  assert.deepEqual(limitarDni("123456789"), {
    valor: "12345678",
    excedido: true,
    invalido: false,
  });
  assert.deepEqual(limitarDni("12345678"), {
    valor: "12345678",
    excedido: false,
    invalido: false,
  });
});

test("descarta texto y lo marca como inválido", () => {
  assert.deepEqual(limitarDni("1234ab56"), {
    valor: "123456",
    excedido: false,
    invalido: true,
  });
  assert.deepEqual(limitarDni("  76716873  "), {
    valor: "76716873",
    excedido: false,
    invalido: false,
  });
});

test("rechaza más de 8 dígitos con el aviso exacto", () => {
  const resultado = validarDni("123456789");
  assert.equal(resultado.valido, false);
  assert.equal(resultado.mensaje, "Solo se permiten 8 dígitos.");
});

test("rechaza letras y caracteres especiales", () => {
  for (const valor of ["abc45678", "1234-678", "12_45678"]) {
    const resultado = validarDni(valor);
    assert.equal(resultado.valido, false);
    assert.match(resultado.mensaje, /solo debe contener números/);
  }
});

test("acepta un código de 4 dígitos", () => {
  assert.deepEqual(validarCodigo(" 1234 "), {
    valido: true,
    codigo: "1234",
  });
});

test("el código vacío pide el código de verificación", () => {
  assert.match(validarCodigo("").mensaje, /Ingrese el código de verificación/);
});

test("el código corto indica cuántos dígitos faltan", () => {
  assert.equal(
    validarCodigo("12").mensaje,
    "El código debe tener 4 dígitos. Faltan 2."
  );
});

test("el código rechaza texto y limita la entrada a 4 caracteres", () => {
  assert.match(validarCodigo("1a").mensaje, /código solo debe contener números/);
  assert.deepEqual(limitarCodigo("1a2345"), {
    valor: "1234",
    excedido: true,
    invalido: true,
  });
});
