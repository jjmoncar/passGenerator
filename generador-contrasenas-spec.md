# Especificación: App Generadora de Contraseñas Seguras (Flask)

## 1. Resumen

Aplicación web hecha con **Python + Flask** que genera contraseñas seguras, evalúa su fuerza y muestra, **al lado de cada contraseña generada**, el tiempo estimado que tardaría en ser descifrada, expresado en **minutos, horas, días, semanas o años**.

Idiomas: **Español, Portugués (Brasil) e Inglés**.

## 2. Objetivos

- Generar contraseñas realmente seguras con aleatoriedad criptográfica.
- Guiar al usuario con recomendaciones claras (mezclar letras, números y símbolos).
- Permitir elegir el método de generación o dejar que la app decida según los ataques más conocidos.
- Mostrar fuerza y tiempo estimado de crackeo por cada contraseña.

## 3. Flujo de usuario

1. El usuario elige el **idioma** (ES / PT-BR / EN). Por defecto se detecta del navegador.
2. La app pregunta **cuántas contraseñas** desea crear (1 a 50).
3. La app pregunta el **método de generación**:
   - Elegir un método específico, o
   - **Automático** (la app elige el mejor método o una combinación).
4. El usuario define la **longitud** (mínimo 8, recomendado 16) y los **tipos de caracteres**.
5. Se muestran las contraseñas generadas en una tabla/lista, cada una con: fuerza, entropía y tiempo estimado de crackeo.
6. El usuario puede copiar una contraseña, copiar todas o descargar un `.txt`.

## 4. Requisitos funcionales

### 4.1 Parámetros de entrada

| Parámetro | Regla |
|---|---|
| Cantidad de contraseñas | Entero de 1 a 50 (por defecto 5) |
| Longitud | Mínimo **8**, máximo 64 (por defecto **16**) |
| Método | `aleatoria`, `frase`, `pronunciable`, `pin`, `automatico` |
| Tipos de caracteres | Ver 4.2 |
| Excluir caracteres ambiguos | Opcional (`O/0`, `l/1/I`, etc.) |

Validación en frontend **y** backend. Si la longitud es menor que 8, se rechaza con mensaje claro.

### 4.2 Tipos de caracteres

Presets rápidos y casillas individuales:

- Solo mayúsculas
- Solo minúsculas
- Letras (mayúsculas + minúsculas)
- Letras + números
- **Todo: letras + números + símbolos (recomendado, marcado por defecto)**

Casillas: ☐ Mayúsculas ☐ Minúsculas ☐ Números ☐ Símbolos.

Reglas:
- Se garantiza **al menos un carácter de cada tipo seleccionado** en cada contraseña.
- Siempre se muestra un banner: *"Recomendamos combinar letras, números y caracteres especiales."*
- Si el usuario elige solo mayúsculas o solo minúsculas, se muestra una advertencia visible indicando que la fuerza es menor.
- Si la longitud es menor que 12, se muestra advertencia y sugerencia de subir a 16.

### 4.3 Métodos de generación

| Método | Descripción | Entropía |
|---|---|---|
| **Aleatoria** | Caracteres al azar del conjunto elegido | `L × log2(N)` |
| **Frase (passphrase)** | Varias palabras al azar de una lista (estilo Diceware, 7776 palabras por idioma), con separador y opcionalmente número/símbolo | `palabras × log2(7776)` |
| **Pronunciable** | Alterna consonantes y vocales para ser fácil de recordar; se complementa con números/símbolos | Menor; se calcula según su estructura |
| **PIN numérico** | Solo dígitos. Mostrar advertencia de baja seguridad | `L × log2(10)` |
| **Automático** | La app elige el método o combina varios (ver 4.4) | Según el método elegido |

Donde `L` = longitud y `N` = tamaño del conjunto de caracteres.

### 4.4 Modo automático (defensa contra ataques conocidos)

El modo automático selecciona el método y los parámetros para resistir los ataques más comunes:

| Ataque | Cómo se mitiga |
|---|---|
| **Fuerza bruta** | Longitud ≥ 16 y conjunto amplio de caracteres |
| **Diccionario** | Se descartan contraseñas con palabras comunes o que coincidan con listas de contraseñas filtradas |
| **Reglas / patrones** (leetspeak, `Password1!`, años, secuencias) | Se descartan patrones predecibles: `123`, `abc`, `qwerty`, repeticiones, fechas, sustituciones típicas |
| **Credential stuffing** | Cada contraseña es única y aleatoria; se recomienda no reutilizarla |
| **Rainbow tables** | Contraseñas largas y no comunes (el salting depende del sitio que las guarde) |
| **Ingeniería social / datos personales** | No se usan datos del usuario; todo es aleatorio |

Lógica sugerida:
- Longitud elegida ≥ 16 y símbolos permitidos → **Aleatoria completa**.
- Usuario quiere recordarla → **Frase** de 5 o más palabras o **Pronunciable** larga.
- Si se pide un lote, se puede **mezclar métodos** y avisar qué método se usó en cada contraseña.
- Si el usuario restringe mucho el conjunto (p. ej., solo minúsculas), la app **aumenta automáticamente la longitud sugerida** para compensar y lo informa.

### 4.5 Medidor de fuerza

Basado en entropía (bits) con penalizaciones por patrones.

| Entropía efectiva | Nivel |
|---|---|
| < 28 bits | Muy débil |
| 28 - 35 bits | Débil |
| 36 - 59 bits | Media |
| 60 - 79 bits | Fuerte |
| ≥ 80 bits | Muy fuerte |

Penalizaciones (reducen la entropía efectiva): aparece en lista de contraseñas comunes, secuencias (`abcd`, `1234`), caminatas de teclado (`qwerty`), repeticiones (`aaaa`), años/fechas, sustituciones leetspeak obvias.

### 4.6 Tiempo estimado de crackeo (requisito clave)

**Cada contraseña generada debe mostrar a su lado el tiempo estimado en minutos, horas, días, semanas o años.**

Fórmula (tiempo promedio):

```
combinaciones = 2 ^ entropia_efectiva
tiempo_segundos = (combinaciones / 2) / intentos_por_segundo
```

Escenarios de ataque (valores configurables en un archivo de constantes):

| Escenario | Intentos/seg (referencia) |
|---|---|
| Ataque online con límite de intentos | 100 |
| Offline, hash lento (bcrypt / Argon2) | 10.000 |
| Offline, hash rápido (MD5 / NTLM) con GPUs potentes | 100.000.000.000 |

**Visualización:**
- Junto a cada contraseña se muestra, por defecto, el escenario más exigente (offline, hash rápido), como peor caso realista.
- Un detalle desplegable muestra los 3 escenarios.
- Se elige la unidad más grande cuyo valor sea ≥ 1, entre: **minutos, horas, días, semanas, años**.
- Menos de 1 minuto: *"menos de 1 minuto"*.
- Valores enormes: notación abreviada, por ejemplo *"más de 1.000 millones de años"*.
- Formato numérico según el idioma (por ejemplo `1.250 años` en ES/PT y `1,250 years` en EN).

Aviso fijo en la interfaz: *"Es una estimación. El tiempo real depende del hardware del atacante y de cómo el sitio almacene la contraseña."*

Ejemplos de salida:

```
Xk9#mQ2$vL7!pR4z   →  Muy fuerte  |  ≈ 98 bits  |  más de 1.000 millones de años
Hello123           →  Muy débil   |  ≈ 20 bits  |  menos de 1 minuto
```

### 4.7 Internacionalización (ES / PT-BR / EN)

- Todos los textos de la interfaz, advertencias, niveles de fuerza y unidades de tiempo se traducen a los tres idiomas.
- Implementación sugerida: diccionarios JSON por idioma (`/translations/es.json`, `pt_BR.json`, `en.json`) o Flask-Babel.
- Las listas de palabras de las frases (passphrase) y las listas de contraseñas comunes existen por idioma.
- Selector de idioma visible en el encabezado; la elección se guarda en `localStorage` o cookie de preferencia (nunca con las contraseñas).

## 5. Requisitos de seguridad

- Usar el módulo `secrets` de Python (**nunca** `random`).
- **No guardar ni registrar contraseñas** en base de datos, archivos ni logs.
- Cabeceras `Cache-Control: no-store` en las respuestas con contraseñas.
- Servir siempre por **HTTPS**.
- Sin cookies de seguimiento ni analítica que reciba contraseñas.
- Limitar la frecuencia de solicitudes (rate limiting) para evitar abuso.
- Opción de copiar al portapapeles con limpieza automática tras 30-60 segundos (donde el navegador lo permita).
- Política de privacidad breve: la app no almacena las contraseñas generadas.

## 6. Arquitectura técnica

**Stack:** Python 3.11+, Flask, Jinja2, HTML/CSS/JS (frontend ligero; Bootstrap o Tailwind opcional).

```
generador-contrasenas/
├── app.py                  # Aplicación Flask y rutas
├── core/
│   ├── generator.py        # Métodos de generación (secrets)
│   ├── strength.py         # Entropía, penalizaciones, niveles
│   ├── crack_time.py       # Estimación de tiempo y formato de unidades
│   └── patterns.py         # Detección de patrones y contraseñas comunes
├── data/
│   ├── wordlists/          # es.txt, pt_BR.txt, en.txt (7776 palabras c/u)
│   └── common_passwords/   # listas de contraseñas comunes
├── translations/           # es.json, pt_BR.json, en.json
├── templates/              # index.html, results parcial
├── static/                 # css, js
├── tests/
├── requirements.txt
└── README.md
```

### Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Página principal (idioma detectado o elegido) |
| POST | `/api/generate` | Genera contraseñas con sus métricas |
| POST | `/api/analyze` | (Opcional) Analiza una contraseña ya escrita por el usuario |
| GET | `/api/translations/<lang>` | Textos de la interfaz |

**Ejemplo de petición** `POST /api/generate`:

```json
{
  "count": 5,
  "length": 16,
  "method": "automatico",
  "charset": { "upper": true, "lower": true, "digits": true, "symbols": true },
  "exclude_ambiguous": false,
  "lang": "es"
}
```

**Ejemplo de respuesta:**

```json
{
  "passwords": [
    {
      "value": "Xk9#mQ2$vL7!pR4z",
      "method": "aleatoria",
      "entropy_bits": 104.9,
      "strength": "muy_fuerte",
      "crack_time": {
        "default": { "value": 1000000000, "unit": "years", "label": "más de 1.000 millones de años" },
        "scenarios": {
          "online": { "label": "más de 1.000 millones de años" },
          "offline_slow": { "label": "más de 1.000 millones de años" },
          "offline_fast": { "label": "más de 1.000 millones de años" }
        }
      },
      "warnings": []
    }
  ]
}
```

## 7. Interfaz (UX)

- Diseño de una sola página, responsivo (móvil primero).
- Asistente simple de pasos o formulario con: cantidad, método, longitud, tipos de caracteres.
- Resultado en lista/tabla: **contraseña | fuerza (barra de color) | tiempo de crackeo**, con botón de copiar por fila.
- Colores del medidor: rojo → naranja → amarillo → verde → verde oscuro.
- Mensajes de recomendación visibles y no intrusivos.
- Modo claro/oscuro (opcional).
- Accesible: contraste adecuado, etiquetas, navegación con teclado.

## 8. Pruebas y criterios de aceptación

- [ ] No se puede generar una contraseña con menos de 8 caracteres (frontend y backend).
- [ ] Cada contraseña incluye al menos un carácter de cada tipo seleccionado.
- [ ] Los presets "solo mayúsculas" y "solo minúsculas" funcionan y muestran advertencia.
- [ ] Cada contraseña muestra su tiempo de crackeo con unidad válida (minutos, horas, días, semanas o años).
- [ ] La interfaz funciona completa en ES, PT-BR y EN.
- [ ] El modo automático elige método y avisa cuál usó.
- [ ] Contraseñas comunes o con patrones obvios se penalizan o se descartan.
- [ ] Ninguna contraseña se almacena ni aparece en logs.
- [ ] Pruebas unitarias de entropía, formato de unidades y generación (distribución uniforme).

## 9. Posibles mejoras futuras

- Analizador de contraseñas existentes (el usuario escribe una y ve su fuerza).
- Verificación de filtraciones con la API *k-anonymity* de Have I Been Pwned (sin enviar la contraseña completa).
- Extensión de navegador o PWA.
- Exportar en CSV compatible con gestores de contraseñas.
- Más idiomas.

## 10. Notas finales

- Los tiempos de crackeo son **estimaciones orientativas**, no garantías.
- Se recomienda a los usuarios usar un **gestor de contraseñas** y activar la **autenticación en dos pasos** (2FA).
