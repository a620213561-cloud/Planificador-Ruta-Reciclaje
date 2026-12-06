from abc import ABC, abstractmethod


# Clase base abstracta
class MaterialReciclable(ABC):

    def __init__(self, nombre, cantidad_kg):
        self.nombre = nombre
        self.cantidad_kg = cantidad_kg

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("El nombre no puede estar vacío.")
        self._nombre = valor.strip()

    @property
    def cantidad_kg(self):
        return self._cantidad_kg

    @cantidad_kg.setter
    def cantidad_kg(self, valor):
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            if isinstance(valor, bool):
                raise ValueError("La cantidad no puede ser negativa.")
            raise TypeError("La cantidad debe ser numérica.")
        if valor < 0:
            raise ValueError("La cantidad no puede ser negativa.")
        self._cantidad_kg = valor

    @abstractmethod
    def tipo_material(self):
        """Cada subclase debe definir su tipo."""
        pass

    def describir(self):
        return (
            f"Material: {self.nombre} | "
            f"Tipo: {self.tipo_material()} | "
            f"Cantidad: {self.cantidad_kg} kg"
        )


# Subclases: herencia y polimorfismo
class Plastico(MaterialReciclable):

    def tipo_material(self):
        return "Plástico"


class Metal(MaterialReciclable):

    def tipo_material(self):
        return "Metal"


class Papel(MaterialReciclable):

    def tipo_material(self):
        return "Papel"


class Electronico(MaterialReciclable):

    def tipo_material(self):
        return "Electrónico"


# Lugar donde se reciben los materiales
class PuntoRecoleccion:

    def __init__(self, codigo, nombre, ubicacion):
        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError("El código y el nombre son obligatorios.")
        self._codigo = codigo.strip()
        self.nombre = nombre
        self.ubicacion = ubicacion
        self._materiales = []

    @property
    def codigo(self):
        return self._codigo

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("El código y el nombre son obligatorios.")
        self._nombre = valor.strip()

    @property
    def ubicacion(self):
        return self._ubicacion

    @ubicacion.setter
    def ubicacion(self, valor):
        self._ubicacion = valor.strip() if isinstance(valor, str) else str(valor)

    @property
    def materiales(self):
        return list(self._materiales)

    def agregar_material(self, material):
        if not isinstance(material, MaterialReciclable):
            raise TypeError("Debe ser un material reciclable válido.")

        self._materiales.append(material)

    def cantidad_total_kg(self):
        return round(sum(m.cantidad_kg for m in self._materiales), 2)

    def describir(self):
        return (
            f"{self.codigo} - {self.nombre} | "
            f"Ubicación: {self.ubicacion} | "
            f"Materiales: {len(self._materiales)} | "
            f"Total: {self.cantidad_total_kg()} kg"
        )


# Ruta con puntos de recolección ordenados y capacidad opcional (US-07)
class Ruta:

    def __init__(self, nombre, capacidad_max_kg=None):
        self.nombre = nombre
        self.capacidad_max_kg = capacidad_max_kg
        self._puntos = []

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("La ruta debe tener un nombre.")
        self._nombre = valor.strip()

    @property
    def capacidad_max_kg(self):
        return self._capacidad_max_kg

    @capacidad_max_kg.setter
    def capacidad_max_kg(self, valor):
        if valor is None:
            self._capacidad_max_kg = None
            return
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            raise TypeError("La capacidad máxima debe ser numérica.")
        if valor <= 0:
            raise ValueError("La capacidad máxima debe ser mayor que cero.")
        self._capacidad_max_kg = valor

    @property
    def puntos(self):
        return list(self._puntos)

    def agregar_punto(self, punto):
        if not isinstance(punto, PuntoRecoleccion):
            raise TypeError("Debe ser un punto de recolección.")

        if any(p.codigo == punto.codigo for p in self._puntos):
            raise ValueError("El punto ya está en esta ruta.")

        nueva_carga = round(self.cantidad_total_kg() + punto.cantidad_total_kg(), 2)
        if self._capacidad_max_kg is not None and nueva_carga > self._capacidad_max_kg:
            raise ValueError(
                f"La carga ({nueva_carga} kg) excede la capacidad máxima "
                f"del vehículo ({self._capacidad_max_kg} kg)."
            )

        self._puntos.append(punto)

    def cantidad_total_kg(self):
        return round(sum(p.cantidad_total_kg() for p in self._puntos), 2)

    def describir(self):
        nombres = " -> ".join(p.nombre for p in self._puntos)
        texto = (
            f"Ruta: {self.nombre} | "
            f"Puntos: {nombres} | "
            f"Carga total: {self.cantidad_total_kg()} kg"
        )
        if self._capacidad_max_kg is not None:
            texto += f" | Capacidad máx: {self._capacidad_max_kg} kg"
        return texto


# Administración de puntos y creación de rutas
class PlanificadorRutas:

    def __init__(self):
        self._puntos = {}

    @property
    def puntos(self):
        return dict(self._puntos)

    def registrar_punto(self, punto):
        if not isinstance(punto, PuntoRecoleccion):
            raise TypeError("Debe ser un punto de recolección válido.")

        if punto.codigo in self._puntos:
            raise ValueError("Ya existe un punto con ese código.")

        self._puntos[punto.codigo] = punto

    def crear_ruta(self, nombre, codigos, capacidad_max_kg=None):
        if not codigos:
            raise ValueError("La ruta necesita al menos un punto.")

        if len(codigos) != len(set(codigos)):
            raise ValueError("La ruta contiene códigos repetidos.")

        ruta = Ruta(nombre, capacidad_max_kg=capacidad_max_kg)

        for codigo in codigos:
            if codigo not in self._puntos:
                raise ValueError(
                    f"No existe el punto con código {codigo}."
                )

            ruta.agregar_punto(self._puntos[codigo])

        return ruta