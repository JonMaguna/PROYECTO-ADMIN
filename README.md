# UFC Estadisticas

Proyecto de la asignatura **Administración de Sistemas**.

Aplicación web pensada para explorar, buscar y comparar las estadísticas de los luchadores de la **UFC**.

---

## Qué se puede hacer en la app

* **Explorar fichas:** Buscar entre miles de peleadores oficiales y ver sus datos clave (altura, alcance, guardia, categoría de peso y récord de victorias y derrotas).
* **Analizar números:** Consultar estadísticas detalladas de golpeo (*striking*), defensa de derribos y rendimiento en el octágono.
* **Comparar cara a cara (*Tale of the Tape*):** Enfocar las estadísticas de dos luchadores en paralelo para ver quién llega con mejores números.

---

## De dónde salen los datos

Toda la información histórica y los registros de los combates provienen de un repositorio público de Kaggle, que recopila estadísticas oficiales de la compañía.

---

## Requisitos Previos

* [Docker](https://docs.docker.com/engine/install/)
* [Docker Compose](https://docs.docker.com/compose/)

## Cómo arrancar

1. Clonar el repo y entrar en la carpeta:
   ```bash
   git clone https://github.com/JonMaguna/PROYECTO-ADMIN.git
   cd PROYECTO-ADMIN
   ```

2. Copiar el archivo de configuración y ajustar las credenciales:
   ```bash
   cp .env.example .env
   ```

3. Levantar los contenedores:
   ```bash
   docker compose up --build -d
   ```

4. Abrir en el navegador: `http://localhost:5000`