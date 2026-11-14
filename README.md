# UFC Estadisticas

Proyecto de la asignatura **Administración de Sistemas**.

Aplicación web pensada para explorar, buscar y comparar las estadísticas de los luchadores de la **UFC**.

---

## Qué se puede hacer en la app

* **Explorar fichas:** Buscar entre miles de peleadores oficiales y ver sus datos clave.
* **Analizar números:** Consultar estadísticas detalladas de golpeo, defensa de derribos y rendimiento en el octágono.
* **Comparar cara a cara (*Tale of the Tape*):** Enfocar las estadísticas de dos luchadores en paralelo para ver quién llega con mejores números.
* **Récords y estadísticas globales:** Consultar promedios físicos por categoría de peso y clasificaciones históricas calculadas en tiempo real por el microservicio `ufc-stats`.

---

## Servicios de la Aplicación

1. **ufc-web:** Aplicación web en Flask con interfaz de usuario y navegación.
2. **ufc-db:** Base de datos PostgreSQL 16 con persistencia mediante volumen Docker.
3. **ufc-logger:** Servicio en segundo plano para auditoría y registro de eventos UDP.
4. **ufc-stats:** Microservicio analítico en Flask para calcular estadísticas agregadas y rankings globales.

---

## De dónde salen los datos

Toda la información histórica y los registros de los combates provienen de un repositorio público de Kaggle, que recopila estadísticas oficiales de la compañía.

---

## Requisitos Previos

* [Docker](https://docs.docker.com/engine/install/)
* [Docker Compose](https://docs.docker.com/compose/)
