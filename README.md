# Planificador de Ruta de Reciclaje

Proyecto integrador de la materia **Programación Orientada a Objetos** enfocado en el **ODS 12: Producción y consumo responsables**. Desarrollado en Python con arquitectura orientada a objetos, demostración en consola, pruebas unitarias con `pytest` e interfaz gráfica de escritorio en `CustomTkinter` con visualización de rutas en mapa de la Ciudad de México.

## Información académica y equipo

- **Institución:** Universidad del Valle de México (UVM) — Campus San Rafael
- **Carrera:** Ingeniería en Sistemas Computacionales
- **Product Owner / Docente:** César Antonio Ríos Olivares
- **Scrum Master:** Rafael Béjar Domínguez
- **Development Team:** Alejandro Gabriel Valdés San Juan y Santiago Vázquez López

## Estructura del proyecto

```text
Planificador-Ruta-Reciclaje/
├── README.md
├── .gitignore
├── docs/
├── src/
│   ├── reciclaje.py      # Clases de dominio POO (encapsulación, herencia, polimorfismo y US-07)
│   ├── main.py           # Demostración funcional en consola
│   └── interfaz.py       # Aplicación de escritorio en CustomTkinter + mapa CDMX
└── tests/
    └── test_reciclaje.py # 16 pruebas unitarias automatizadas con pytest