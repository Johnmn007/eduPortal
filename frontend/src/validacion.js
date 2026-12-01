const longitudConfigurada = Number(import.meta.env?.VITE_CODIGO_LONGITUD ?? 4);

export const LONGITUD_CODIGO = [4, 6].includes(longitudConfigurada)
  ? longitudConfigurada
  : 4;

function validarNumero(valor, etiqueta, largo) {
  const texto = (valor ?? "").trim();

  if (texto.length === 0) {
    return {
      valido: false,
      mensaje:
        etiqueta === "DNI"
          ? "Ingrese el DNI del estudiante."
          : "Ingrese el código de verificación.",
    };
  }

  if (!/^[0-9]+$/.test(texto)) {
    return {
      valido: false,
      mensaje: `El ${etiqueta} solo debe contener números.`,
    };
  }

  if (texto.length < largo) {
    return {
      valido: false,
      mensaje: `El ${etiqueta} debe tener ${largo} dígitos. Faltan ${largo - texto.length}.`,
    };
  }

  if (texto.length > largo) {
    return { valido: false, mensaje: `Solo se permiten ${largo} dígitos.` };
  }

  return { valido: true, valor: texto };
}

function limitarNumero(valor, largo) {
  const texto = String(valor ?? "").trim();
  const invalido = /[^0-9]/.test(texto);

  return {
    valor: texto.replace(/[^0-9]/g, "").slice(0, largo),
    excedido: texto.length > largo,
    invalido,
  };
}

export function validarDni(valor) {
  const resultado = validarNumero(valor, "DNI", 8);
  return resultado.valido ? { valido: true, dni: resultado.valor } : resultado;
}

export function validarCodigo(valor) {
  const resultado = validarNumero(valor, "código", LONGITUD_CODIGO);
  return resultado.valido ? { valido: true, codigo: resultado.valor } : resultado;
}

export function limitarDni(valor) {
  return limitarNumero(valor, 8);
}

export function limitarCodigo(valor) {
  return limitarNumero(valor, LONGITUD_CODIGO);
}
