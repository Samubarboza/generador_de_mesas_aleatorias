### Generador de mesas aleatorias

Aplicacion desarrollada en Python para generar mesas de forma aleatoria, manteniendo reglas de composicion y evitando repeticiones anteriores.

Diseñada para los bootcamps donde se requiera distribuir participantes en mesas equilibradas.

---

### Objetivo del proyecto

Facilitar la organizacion de participantes en mesas de trabajo de manera automatica, asegurando:

- Composicion balanceada entre hombres y mujeres
- Maximo de 5 personas por mesa
- Evitar repetir combinaciones anteriores
- Numeracion valida de mesas (saltando mesas prohibidas)

---

### Reglas de generacion

Las reglas estan definidas en `config/settings.py`.

### Historial

El sistema evita repetir mesas exactas ya registradas en `historial.json`.

> Una mesa se considera repetida si contiene exactamente los mismos integrantes, sin importar el orden.

---

### Estructura del Proyecto

```
GENERADOR_DE_MESAS_ALEATORIAS/
│
├── config/
│   └── settings.py
│
├── core/
│   └── generador_mesas.py
│
├── persistence/
│   ├── excel_exporter.py
│   ├── json_manager.py
│   └── pdf_exporter.py
│
├── ui/
│   └── app.py
│
├── main.py
├── requirements.txt
└── README.md
```

---

### Arquitectura

El proyecto está organizado siguiendo una separación por responsabilidades:

#### `config/`

Contiene configuraciones y reglas del sistema.

#### `core/`

Lagica de negocio:

- Generacion de mesas
- Balanceo
- Correccion de mesas pequeñas
- Validacion contra historial

#### `persistence/`

Manejo de datos:

- Lectura y escritura de JSON
- Exportacion a Excel (openpyxl)
- Exportacion a PDF (reportlab)

#### `ui/`

Interfaz gráfica desarrollada con Tkinter.

#### `main.py`

Punto de entrada del sistema.

---

### Persistencia de Datos

El sistema utiliza archivos JSON para guardar información:

#### `nombres.json`

Contiene los participantes separados por género:

```json
{
  "hombres": ["Juan", "Pedro"],
  "mujeres": ["Ana", "María"]
}
```

Este archivo puede editarse manualmente para mayor practicidad.

---

#### `historial.json`

Guarda las mesas generadas anteriormente para evitar repeticiones.

Ejemplo conceptual:

```json
[["Juan", "Ana", "Pedro", "María", "Carlos"]]
```

---

#### Carga desde excel

El sistema permite importar participantes desde un archivo `.xlsx`.

#### Formato esperado:

| Columna A | Columna B |
| --------- | --------- |
| Hombre    | Mujer     |
| Juan      | Ana       |
| Pedro     | María     |

- La fila 1 se considera encabezado.
- Desde la fila 2 se leen los datos.

---

### Exportacion

#### Excel

Genera un archivo con formato:

```
Mesa 3
Ana
Juan
Pedro
María
Carlos
```

Incluye:

- Bordes
- Ajuste automatico de ancho
- Numeracion valida de mesas

#### PDF

Genera un documento listo para imprimir con:

- Tatulo
- Listado por mesa

---
