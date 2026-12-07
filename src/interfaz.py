
import customtkinter as ctk
try:
    import tkintermapview
except ImportError:
    tkintermapview = None

from reciclaje import (
    Plastico,
    Metal,
    Papel,
    Electronico,
    PuntoRecoleccion,
    PlanificadorRutas,
)

# Configuración visual
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")


class AplicacionReciclaje(ctk.CTk):
    def __init__(self):
        super().__init__()

                # Registros temporales de materiales
        self.materiales = []

        self.planificador = PlanificadorRutas()
        self.rutas = []

        # Ventana principal
        self.title("Planificador de Ruta de Reciclaje")
        self.geometry("1100x700")
        self.minsize(900, 600)

        # Fondo de la aplicación
        self.configure(fg_color="#F4F7F6")

        # Panel lateral
        self.menu = ctk.CTkFrame(
            self,
            width=250,
            corner_radius=0,
            fg_color="#063D2E"
        )
        self.menu.pack(side="left", fill="y")
        self.menu.pack_propagate(False)

        # Nombre del sistema
        self.logo = ctk.CTkLabel(
            self.menu,
            text="♻  Planificador\n     de Reciclaje",
            font=("Arial", 23, "bold"),
            text_color="white"
        )
        self.logo.pack(pady=(45, 50))

        # Botones del menú
        opciones = [
            "Inicio",
            "Puntos de recolección",
            "Materiales",
            "Rutas",
            "Reportes",
            "Configuración"
        ]

        for opcion in opciones:
            boton = ctk.CTkButton(
                self.menu,
                text=opcion,
                height=45,
                fg_color="transparent",
                hover_color="#087A53",
                anchor="w",
                font=("Arial", 15),
                command=lambda nombre=opcion: self.abrir_seccion(nombre)
            )
            boton.pack(fill="x", padx=15, pady=5)

        # Área principal
        self.contenido = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.contenido.pack(
            side="left",
            fill="both",
            expand=True,
            padx=35,
            pady=35
        )

                # Mostrar el Dashboard al iniciar la aplicación
        self.mostrar_dashboard() 

        self.mostrar_login()

    def mostrar_dashboard(self):
        # Limpiar el contenido anterior
        for elemento in self.contenido.winfo_children():
            elemento.destroy()

        self.titulo = ctk.CTkLabel(
            self.contenido,
            text="Dashboard",
            font=("Arial", 30, "bold"),
            text_color="#10201B"
        )
        self.titulo.pack(anchor="w")

        self.subtitulo = ctk.CTkLabel(
            self.contenido,
            text="Resumen general del sistema",
            font=("Arial", 15),
            text_color="#64748B"
        )
        self.subtitulo.pack(anchor="w", pady=(2, 15))

        # Contenedor de tarjetas de estadísticas
        self.tarjetas = ctk.CTkFrame(
            self.contenido,
            fg_color="transparent"
        )
        self.tarjetas.pack(fill="x", pady=(0, 15))

        total_kg = sum(m["objeto"].cantidad_kg for m in self.materiales)
        tipos_registrados = len(
            set(m["objeto"].tipo_material() for m in self.materiales)
        )

        estadisticas = [
            ("📍 Puntos de recolección", str(len(self.planificador.puntos)), "#E1F8EC"),
            ("♻️ Materiales recolectados", f"{total_kg:.2f} kg", "#E1F8EC"),
            ("🚚 Rutas creadas", str(len(self.rutas)), "#E8F3FF"),
            ("📦 Tipos de materiales", str(tipos_registrados), "#F1E8FF")
        ]

        for columna, (nombre, valor, color) in enumerate(estadisticas):
            tarjeta = ctk.CTkFrame(
                self.tarjetas,
                fg_color="white",
                corner_radius=12,
                border_width=1,
                border_color="#E2E8F0"
            )
            tarjeta.grid(row=0, column=columna, padx=5, sticky="nsew")

            ctk.CTkLabel(
                tarjeta,
                text=nombre,
                font=("Arial", 12),
                text_color="#475569",
                wraplength=150
            ).pack(padx=12, pady=(14, 4))

            ctk.CTkLabel(
                tarjeta,
                text=valor,
                font=("Arial", 25, "bold"),
                text_color="#087A53"
            ).pack(padx=12, pady=(0, 14))

            self.tarjetas.grid_columnconfigure(columna, weight=1)

        # Sección inferior en dos columnas (Mapa + Resúmenes)
        inferior = ctk.CTkFrame(self.contenido, fg_color="transparent")
        inferior.pack(fill="both", expand=True)
        inferior.grid_columnconfigure(0, weight=3)
        inferior.grid_columnconfigure(1, weight=2)
        inferior.grid_rowconfigure(0, weight=1)

        # Panel izquierdo: Mapa de la última ruta creada
        panel_mapa = ctk.CTkFrame(
            inferior,
            fg_color="white",
            corner_radius=12,
            border_width=1,
            border_color="#E2E8F0"
        )
        panel_mapa.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        enc_mapa = ctk.CTkFrame(panel_mapa, fg_color="transparent")
        enc_mapa.pack(fill="x", padx=15, pady=(12, 6))

        titulo_mapa = (
            f"Última ruta: {self.rutas[-1].nombre} ({self.rutas[-1].cantidad_total_kg():g} kg)"
            if self.rutas
            else "Última ruta creada (CDMX)"
        )
        ctk.CTkLabel(
            enc_mapa,
            text=titulo_mapa,
            font=("Arial", 15, "bold"),
            text_color="#10201B"
        ).pack(side="left")

        if tkintermapview is not None:
            mapa = tkintermapview.TkinterMapView(panel_mapa, corner_radius=10)
            mapa.pack(fill="both", expand=True, padx=12, pady=(0, 12))

            if self.rutas and self.rutas[-1].puntos:
                ultima = self.rutas[-1]
                coords = [
                    self._coordenadas_punto(p, i)
                    for i, p in enumerate(ultima.puntos, start=1)
                ]
                lat_p = sum(c[0] for c in coords) / len(coords)
                lon_p = sum(c[1] for c in coords) / len(coords)
                mapa.set_position(lat_p, lon_p)
                mapa.set_zoom(12)

                for i, (punto, (lat, lon)) in enumerate(
                    zip(ultima.puntos, coords), start=1
                ):
                    mapa.set_marker(lat, lon, text=f"{i}. {punto.nombre}")

                if len(coords) >= 2:
                    mapa.set_path(coords, color="#007A43", width=4)
            else:
                mapa.set_position(19.4326, -99.1332)
                mapa.set_zoom(11)
        else:
            ctk.CTkLabel(
                panel_mapa,
                text="Mapa interactivo disponible con tkintermapview.",
                font=("Arial", 13),
                text_color="#64748B"
            ).pack(expand=True)

        # Panel derecho: Rutas recientes y Puntos recientes
        panel_der = ctk.CTkFrame(inferior, fg_color="transparent")
        panel_der.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        panel_der.grid_rowconfigure(0, weight=1)
        panel_der.grid_rowconfigure(1, weight=1)
        panel_der.grid_columnconfigure(0, weight=1)

        # Tarjeta superior derecha: Rutas recientes
        card_rutas = ctk.CTkFrame(
            panel_der,
            fg_color="white",
            corner_radius=12,
            border_width=1,
            border_color="#E2E8F0"
        )
        card_rutas.grid(row=0, column=0, sticky="nsew", pady=(0, 8))

        hdr_r = ctk.CTkFrame(card_rutas, fg_color="transparent")
        hdr_r.pack(fill="x", padx=15, pady=(12, 6))

        ctk.CTkLabel(
            hdr_r,
            text="Rutas recientes",
            font=("Arial", 15, "bold"),
            text_color="#10201B"
        ).pack(side="left")

        ctk.CTkButton(
            hdr_r,
            text="Ver todas →",
            width=80,
            height=24,
            fg_color="transparent",
            hover_color="#E1F8EC",
            text_color="#007A43",
            font=("Arial", 12, "bold"),
            command=self.mostrar_rutas
        ).pack(side="right")

        if not self.rutas:
            ctk.CTkLabel(
                card_rutas,
                text="Aún no hay rutas. Crea una o carga la demo en Configuración.",
                font=("Arial", 12),
                text_color="#64748B",
                wraplength=260,
                justify="left"
            ).pack(anchor="w", padx=15, pady=8)
        else:
            for ruta in self.rutas[-3:]:
                fila_r = ctk.CTkFrame(card_rutas, fg_color="#F8FAFC", corner_radius=8)
                fila_r.pack(fill="x", padx=12, pady=4)

                ctk.CTkLabel(
                    fila_r,
                    text=f"{ruta.nombre}  •  {len(ruta.puntos)} pts  •  {ruta.cantidad_total_kg():g} kg",
                    font=("Arial", 12),
                    text_color="#334155"
                ).pack(side="left", padx=10, pady=6)

                ctk.CTkButton(
                    fila_r,
                    text="Ver",
                    width=48,
                    height=24,
                    fg_color="#E1F8EC",
                    hover_color="#C6F0DA",
                    text_color="#087A53",
                    font=("Arial", 11, "bold"),
                    command=lambda r=ruta: self.mostrar_detalle_ruta(r)
                ).pack(side="right", padx=8, pady=5)

        # Tarjeta inferior derecha: Puntos recientes
        card_puntos = ctk.CTkFrame(
            panel_der,
            fg_color="white",
            corner_radius=12,
            border_width=1,
            border_color="#E2E8F0"
        )
        card_puntos.grid(row=1, column=0, sticky="nsew", pady=(8, 0))

        hdr_p = ctk.CTkFrame(card_puntos, fg_color="transparent")
        hdr_p.pack(fill="x", padx=15, pady=(12, 6))

        ctk.CTkLabel(
            hdr_p,
            text="Puntos recientes",
            font=("Arial", 15, "bold"),
            text_color="#10201B"
        ).pack(side="left")

        ctk.CTkButton(
            hdr_p,
            text="Ver todos →",
            width=80,
            height=24,
            fg_color="transparent",
            hover_color="#E1F8EC",
            text_color="#007A43",
            font=("Arial", 12, "bold"),
            command=self.mostrar_puntos
        ).pack(side="right")

        puntos_lista = list(self.planificador.puntos.values())
        if not puntos_lista:
            ctk.CTkLabel(
                card_puntos,
                text="Aún no hay puntos registrados.",
                font=("Arial", 12),
                text_color="#64748B"
            ).pack(anchor="w", padx=15, pady=8)
        else:
            for punto in puntos_lista[-3:]:
                fila_p = ctk.CTkFrame(card_puntos, fg_color="#F8FAFC", corner_radius=8)
                fila_p.pack(fill="x", padx=12, pady=4)

                ctk.CTkLabel(
                    fila_p,
                    text=f"{punto.codigo} - {punto.nombre} ({punto.ubicacion})",
                    font=("Arial", 12),
                    text_color="#334155"
                ).pack(side="left", padx=10, pady=6)

                ctk.CTkLabel(
                    fila_p,
                    text=f"{punto.cantidad_total_kg():g} kg",
                    font=("Arial", 12, "bold"),
                    text_color="#087A53"
                ).pack(side="right", padx=10, pady=6)

    def mostrar_puntos(self):
        for elemento in self.contenido.winfo_children():
            elemento.destroy()

        ctk.CTkLabel(
            self.contenido,
            text="Puntos de recolección",
            font=("Arial", 32, "bold"),
            text_color="#10201B"
        ).pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(
            self.contenido,
            text="Registra y consulta los puntos de acopio disponibles.",
            font=("Arial", 16),
            text_color="#64748B"
        ).pack(anchor="w")

        ctk.CTkButton(
            self.contenido,
            text="+ Agregar punto",
            font=("Arial", 15, "bold"),
            fg_color="#007A43",
            hover_color="#005C32",
            height=45,
            corner_radius=10,
            command=self.mostrar_formulario_punto
        ).pack(anchor="e", pady=(20, 10))

        tabla = ctk.CTkFrame(
            self.contenido,
            fg_color="white",
            corner_radius=10
        )
        tabla.pack(fill="x", pady=(15, 10))

        encabezados = ["Código", "Nombre", "Ubicación", "Materiales", "Carga total (kg)"]
        for columna, texto in enumerate(encabezados):
            ctk.CTkLabel(
                tabla,
                text=texto,
                font=("Arial", 13, "bold"),
                text_color="#10201B"
            ).grid(row=0, column=columna, padx=12, pady=15, sticky="w")
            tabla.grid_columnconfigure(columna, weight=1)

        for fila, punto in enumerate(self.planificador.puntos.values(), start=1):
            datos = [
                punto.codigo,
                punto.nombre,
                punto.ubicacion,
                str(len(punto.materiales)),
                f"{punto.cantidad_total_kg():g} kg"
            ]
            for columna, valor in enumerate(datos):
                ctk.CTkLabel(
                    tabla,
                    text=valor,
                    font=("Arial", 12),
                    text_color="#475569",
                    wraplength=180
                ).grid(row=fila, column=columna, padx=12, pady=10, sticky="w") 
    def abrir_seccion(self, nombre):

        
        # Mostrar el Dashboard al seleccionar Inicio
        if nombre == "Inicio":
            self.mostrar_dashboard()
            return
        
        if nombre == "Puntos de recolección":
            self.mostrar_puntos()
            return

        if nombre == "Rutas":
            self.mostrar_rutas()
            return
        
        if nombre == "Reportes":
            self.mostrar_reportes()
            return
        
        if nombre == "Configuración":
            self.mostrar_configuracion()
            return
        
        if nombre == "Materiales":
            self.mostrar_materiales()
            return
        
        # Eliminar el contenido actual de la pantalla
        for elemento in self.contenido.winfo_children():
            elemento.destroy()

        # Mostrar el título de la sección seleccionada
        titulo = ctk.CTkLabel(
            self.contenido,
            text=nombre,
            font=("Arial", 32, "bold"),
            text_color="#10201B"
        )
        titulo.pack(anchor="w", pady=(0, 10))

        if nombre == "Materiales":
            descripcion = (
                "Administra los materiales reciclables "
                "y sus cantidades en kilogramos."
            )
        else:
            descripcion = f"Sección de {nombre} en desarrollo."

        ctk.CTkLabel(
            self.contenido,
            text=descripcion,
            font=("Arial", 16),
            text_color="#64748B"
        ).pack(anchor="w")

                # Botón para agregar materiales
        if nombre == "Materiales":
            boton_agregar = ctk.CTkButton(
                self.contenido,
                text="+ Agregar material",
                font=("Arial", 15, "bold"),
                fg_color="#007A43",
                hover_color="#005C32",
                height=45,
                corner_radius=10,
                command=self.mostrar_formulario_material
            )
            boton_agregar.pack(anchor="e", pady=(20, 10))
            
            # Tabla de materiales registrados
            tabla = ctk.CTkFrame(
                self.contenido,
                fg_color="white",
                corner_radius=10
            )
            tabla.pack(fill="x", pady=(15, 10))

            encabezados = ["Tipo", "Nombre", "Cantidad (kg)", "Descripción"]

            for columna, texto in enumerate(encabezados):
                etiqueta = ctk.CTkLabel(
                    tabla,
                    text=texto,
                    font=("Arial", 13, "bold"),
                    text_color="#10201B"
                )
                etiqueta.grid(
                    row=0,
                    column=columna,
                    padx=12,
                    pady=15,
                    sticky="w"
                )
                tabla.grid_columnconfigure(columna, weight=1)
                
            # Mostrar los materiales registrados
            for fila, material in enumerate(self.materiales, start=1):
                obj = material["objeto"]
                datos = [
                    obj.tipo_material(),
                    obj.nombre,
                    f"{obj.cantidad_kg:g} kg",
                    material["descripcion"]
                ]

                for columna, valor in enumerate(datos):
                    etiqueta = ctk.CTkLabel(
                        tabla,
                        text=valor,
                        font=("Arial", 12),
                        text_color="#475569",
                        wraplength=180
                    )
                    etiqueta.grid(
                        row=fila,
                        column=columna,
                        padx=12,
                        pady=10,
                        sticky="w"
                    )



            
    def mostrar_formulario_material(self):
        # Crear ventana secundaria
        self.ventana_material = ctk.CTkToplevel(self)
        self.ventana_material.title("Agregar material reciclable")
        self.ventana_material.geometry("450x600")
        self.ventana_material.resizable(False, False)
        self.ventana_material.grab_set()

        ctk.CTkLabel(
            self.ventana_material,
            text="Agregar material reciclable",
            font=("Arial", 23, "bold")
        ).pack(pady=(25, 20))

        # Seleccionar tipo de material
        ctk.CTkLabel(
            self.ventana_material,
            text="Tipo de material"
        ).pack(pady=(5, 5))

        self.tipo_material = ctk.CTkOptionMenu(
            self.ventana_material,
            values=["Plástico", "Metal", "Papel", "Electrónico"],
            width=330
        )
        self.tipo_material.pack(pady=(0, 15))

        # Nombre del material
        self.nombre_material = ctk.CTkEntry(
            self.ventana_material,
            placeholder_text="Ejemplo: Botellas PET",
            width=330
        )
        self.nombre_material.pack(pady=10)

        # Cantidad en kilogramos
        self.peso_material = ctk.CTkEntry(
            self.ventana_material,
            placeholder_text="Cantidad en kg (ejemplo: 25.5)",
            width=330
        )
        self.peso_material.pack(pady=10)

        # Descripción
        self.descripcion_material = ctk.CTkEntry(
            self.ventana_material,
            placeholder_text="Descripción del material",
            width=330
        )
        self.descripcion_material.pack(pady=10)
        # Punto de recolección (opcional)
        ctk.CTkLabel(
            self.ventana_material,
            text="Punto de recolección"
        ).pack(pady=(5, 5))

        opciones_puntos = ["Sin punto asignado"] + [
            f"{p.codigo} - {p.nombre}"
            for p in self.planificador.puntos.values()
        ]
        self.punto_material = ctk.CTkOptionMenu(
            self.ventana_material,
            values=opciones_puntos,
            width=330
        )
        self.punto_material.pack(pady=(0, 10))
        # Botón guardar
        ctk.CTkButton(
            self.ventana_material,
            text="Guardar material",
            fg_color="#007A43",
            hover_color="#005C32",
            width=330,
            height=45,
            command=self.guardar_material
        ).pack(pady=25)


    def guardar_material(self):
        from tkinter import messagebox

        tipo = self.tipo_material.get()
        nombre = self.nombre_material.get().strip()
        peso_texto = self.peso_material.get().strip()
        descripcion = self.descripcion_material.get().strip()

        if not nombre or not peso_texto:
            messagebox.showwarning(
                "Datos incompletos",
                "Ingresa el nombre y el peso del material."
            )
            return

        try:
            peso = float(peso_texto.replace(",", "."))
            if peso <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Error",
                "El peso debe ser un número mayor que cero."
            )
            return

        clases_material = {
            "Plástico": Plastico,
            "Metal": Metal,
            "Papel": Papel,
            "Electrónico": Electronico,
        }

        try:
            material_obj = clases_material[tipo](nombre, peso)
        except (ValueError, TypeError) as error:
            messagebox.showerror("Error", str(error))
            return
        
        punto_sel = self.punto_material.get()
        if punto_sel != "Sin punto asignado":
            codigo_punto = punto_sel.split(" - ")[0]
            self.planificador.puntos[codigo_punto].agregar_material(material_obj)

        from datetime import datetime

        self.materiales.append({
            "objeto": material_obj,
            "descripcion": descripcion,
            "fecha": datetime.now().strftime("%d/%m/%Y %H:%M")
        })
        self.ventana_material.destroy()
        self.abrir_seccion("Materiales")

        messagebox.showinfo(
            "Registro exitoso",
            f"Se registró {nombre} con {peso:g} kg."
        )

    def mostrar_formulario_punto(self):
        self.ventana_punto = ctk.CTkToplevel(self)
        self.ventana_punto.title("Agregar punto de recolección")
        self.ventana_punto.geometry("450x420")
        self.ventana_punto.resizable(False, False)
        self.ventana_punto.grab_set()

        ctk.CTkLabel(
            self.ventana_punto,
            text="Agregar punto de recolección",
            font=("Arial", 22, "bold")
        ).pack(pady=(25, 20))

        self.codigo_punto = ctk.CTkEntry(
            self.ventana_punto,
            placeholder_text="Código (ejemplo: P001)",
            width=330
        )
        self.codigo_punto.pack(pady=10)

        self.nombre_punto = ctk.CTkEntry(
            self.ventana_punto,
            placeholder_text="Nombre (ejemplo: Centro Norte)",
            width=330
        )
        self.nombre_punto.pack(pady=10)

        ctk.CTkLabel(
            self.ventana_punto,
            text="Ubicación (Alcaldía CDMX)"
        ).pack(pady=(5, 4))

        self.ubicacion_punto = ctk.CTkOptionMenu(
            self.ventana_punto,
            values=[
                "Álvaro Obregón",
                "Azcapotzalco",
                "Benito Juárez",
                "Coyoacán",
                "Cuajimalpa",
                "Cuauhtémoc",
                "Gustavo A. Madero",
                "Iztacalco",
                "Iztapalapa",
                "Magdalena Contreras",
                "Miguel Hidalgo",
                "Milpa Alta",
                "Tláhuac",
                "Tlalpan",
                "Venustiano Carranza",
                "Xochimilco",
            ],
            width=330
        )
        self.ubicacion_punto.pack(pady=(0, 10))
        ctk.CTkButton(
            self.ventana_punto,
            text="Guardar punto",
            fg_color="#007A43",
            hover_color="#005C32",
            width=330,
            height=45,
            command=self.guardar_punto
        ).pack(pady=25)

    def guardar_punto(self):
        from tkinter import messagebox

        codigo = self.codigo_punto.get().strip()
        nombre = self.nombre_punto.get().strip()
        ubicacion = self.ubicacion_punto.get().strip()

        if not codigo or not nombre or not ubicacion:
            messagebox.showwarning(
                "Datos incompletos",
                "Ingresa código, nombre y ubicación del punto."
            )
            return

        try:
            punto = PuntoRecoleccion(codigo, nombre, ubicacion)
            self.planificador.registrar_punto(punto)
        except ValueError as error:
            messagebox.showerror("Error", str(error))
            return

        self.ventana_punto.destroy()
        self.mostrar_puntos()

        messagebox.showinfo(
            "Registro exitoso",
            f"Se registró el punto {codigo} - {nombre}."
        )
    def mostrar_rutas(self):
        for elemento in self.contenido.winfo_children():
            elemento.destroy()

        ctk.CTkLabel(
            self.contenido,
            text="Rutas",
            font=("Arial", 32, "bold"),
            text_color="#10201B"
        ).pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(
            self.contenido,
            text="Crea y consulta recorridos ordenados de recolección.",
            font=("Arial", 16),
            text_color="#64748B"
        ).pack(anchor="w")

        ctk.CTkButton(
            self.contenido,
            text="+ Crear ruta",
            font=("Arial", 15, "bold"),
            fg_color="#007A43",
            hover_color="#005C32",
            height=45,
            corner_radius=10,
            command=self.mostrar_formulario_ruta
        ).pack(anchor="e", pady=(20, 10))

        tabla = ctk.CTkFrame(
            self.contenido,
            fg_color="white",
            corner_radius=10
        )
        tabla.pack(fill="x", pady=(15, 10))

        encabezados = ["Nombre", "Recorrido (orden)", "Carga / Capacidad", "Acción"]
        for columna, texto in enumerate(encabezados):
            ctk.CTkLabel(
                tabla,
                text=texto,
                font=("Arial", 13, "bold"),
                text_color="#10201B"
            ).grid(row=0, column=columna, padx=12, pady=15, sticky="w")
            tabla.grid_columnconfigure(columna, weight=1)

        for fila, ruta in enumerate(self.rutas, start=1):
            recorrido = " -> ".join(f"{p.codigo} ({p.nombre})" for p in ruta.puntos)
            if ruta.capacidad_max_kg is not None:
                carga_txt = f"{ruta.cantidad_total_kg():g} / {ruta.capacidad_max_kg:g} kg"
            else:
                carga_txt = f"{ruta.cantidad_total_kg():g} kg"

            for columna, valor in enumerate([ruta.nombre, recorrido, carga_txt]):
                ctk.CTkLabel(
                    tabla,
                    text=valor,
                    font=("Arial", 12),
                    text_color="#475569",
                    wraplength=220
                ).grid(row=fila, column=columna, padx=12, pady=10, sticky="w")

            ctk.CTkButton(
                tabla,
                text="Ver detalle",
                width=100,
                height=30,
                fg_color="#E1F8EC",
                hover_color="#C6F0DA",
                text_color="#087A53",
                font=("Arial", 12, "bold"),
                command=lambda r=ruta: self.mostrar_detalle_ruta(r)
            ).grid(row=fila, column=3, padx=12, pady=10, sticky="w")

    def _coordenadas_punto(self, punto, indice):
        zonas_cdmx = {
            "álvaro obregón": (19.3587, -99.2033),
            "alvaro obregon": (19.3587, -99.2033),
            "azcapotzalco": (19.4869, -99.1859),
            "benito juárez": (19.3719, -99.1578),
            "benito juarez": (19.3719, -99.1578),
            "coyoacán": (19.3467, -99.1617),
            "coyoacan": (19.3467, -99.1617),
            "cuajimalpa": (19.3563, -99.2997),
            "cuauhtémoc": (19.4326, -99.1460),
            "cuauhtemoc": (19.4326, -99.1460),
            "gustavo a. madero": (19.4829, -99.1135),
            "iztacalco": (19.3959, -99.0977),
            "iztapalapa": (19.3574, -99.0671),
            "magdalena contreras": (19.3055, -99.2412),
            "miguel hidalgo": (19.4326, -99.2030),
            "milpa alta": (19.1915, -99.0230),
            "tláhuac": (19.2869, -99.0050),
            "tlahuac": (19.2869, -99.0050),
            "tlalpan": (19.2951, -99.1621),
            "venustiano carranza": (19.4195, -99.1136),
            "xochimilco": (19.2635, -99.1048),
            "centro norte": (19.4830, -99.1460),
            "parque central": (19.4360, -99.1440),
            "san rafael": (19.4375, -99.1620),
            "polanco": (19.4335, -99.1930),
            "lagunilla": (19.4426, -99.1361),
            "universidad": (19.3322, -99.1871),
            "roma": (19.4194, -99.1627),
            "condesa": (19.4111, -99.1743),
        }

        texto = f"{punto.nombre} {punto.ubicacion}".lower()
        for clave, coords in zonas_cdmx.items():
            if clave in texto:
                return coords
        # Respaldo distribuido en CDMX si es un nombre distinto
        return (19.4326 + (indice - 1) * 0.015, -99.1332 - (indice - 1) * 0.012)

    def mostrar_detalle_ruta(self, ruta):
        if not hasattr(self, "estado_paradas"):
            self.estado_paradas = {}

        for elemento in self.contenido.winfo_children():
            elemento.destroy()

        barra_sup = ctk.CTkFrame(self.contenido, fg_color="transparent")
        barra_sup.pack(fill="x", pady=(0, 10))

        ctk.CTkButton(
            barra_sup,
            text="← Volver a rutas",
            width=140,
            height=34,
            fg_color="#E2E8F0",
            hover_color="#CBD5E1",
            text_color="#1E293B",
            font=("Arial", 13, "bold"),
            command=self.mostrar_rutas
        ).pack(side="left", padx=(0, 15))

        ctk.CTkLabel(
            barra_sup,
            text=ruta.nombre,
            font=("Arial", 28, "bold"),
            text_color="#10201B"
        ).pack(side="left")

        info = f"Puntos: {len(ruta.puntos)}  |  Carga total: {ruta.cantidad_total_kg():g} kg"
        if ruta.capacidad_max_kg is not None:
            info += f"  |  Capacidad máx: {ruta.capacidad_max_kg:g} kg"

        ctk.CTkLabel(
            self.contenido,
            text=info,
            font=("Arial", 15),
            text_color="#087A53"
        ).pack(anchor="w", pady=(5, 15))

        # Contenedor en dos columnas: paradas a la izquierda, mapa a la derecha
        cuerpo = ctk.CTkFrame(self.contenido, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True)
        cuerpo.grid_columnconfigure(0, weight=1)
        cuerpo.grid_columnconfigure(1, weight=1)
        cuerpo.grid_rowconfigure(0, weight=1)

        lista = ctk.CTkScrollableFrame(
            cuerpo,
            fg_color="white",
            corner_radius=12
        )
        lista.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        coordenadas = []
        for indice, punto in enumerate(ruta.puntos, start=1):
            coordenadas.append(self._coordenadas_punto(punto, indice))
            clave = (ruta.nombre, punto.codigo)
            completado = self.estado_paradas.get(clave, False)

            fila = ctk.CTkFrame(lista, fg_color="#F8FAFC", corner_radius=10)
            fila.pack(fill="x", padx=10, pady=8)

            ctk.CTkLabel(
                fila,
                text=str(indice),
                width=30,
                height=30,
                corner_radius=15,
                fg_color="#007A43",
                text_color="white",
                font=("Arial", 13, "bold")
            ).pack(side="left", padx=10, pady=12)

            tipos = sorted(set(m.tipo_material() for m in punto.materiales))
            resumen_mat = ", ".join(tipos) if tipos else "Sin materiales"

            texto_frame = ctk.CTkFrame(fila, fg_color="transparent")
            texto_frame.pack(side="left", fill="x", expand=True, pady=8)

            ctk.CTkLabel(
                texto_frame,
                text=f"{punto.codigo} - {punto.nombre}",
                font=("Arial", 14, "bold"),
                text_color="#10201B"
            ).pack(anchor="w")

            ctk.CTkLabel(
                texto_frame,
                text=f"{resumen_mat} • {punto.cantidad_total_kg():g} kg",
                font=("Arial", 12),
                text_color="#64748B"
            ).pack(anchor="w")

            def alternar(c=clave, r=ruta):
                self.estado_paradas[c] = not self.estado_paradas.get(c, False)
                self.mostrar_detalle_ruta(r)

            ctk.CTkButton(
                fila,
                text="Completado" if completado else "Pendiente",
                width=95,
                height=30,
                fg_color="#DCFCE7" if completado else "#FEF3C7",
                hover_color="#BBF7D0" if completado else "#FDE68A",
                text_color="#166534" if completado else "#92400E",
                font=("Arial", 11, "bold"),
                command=alternar
            ).pack(side="right", padx=10)

        # Panel derecho: Mapa interactivo de CDMX
        panel_mapa = ctk.CTkFrame(
            cuerpo,
            fg_color="white",
            corner_radius=12,
            border_width=1,
            border_color="#E2E8F0"
        )
        panel_mapa.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        ctk.CTkLabel(
            panel_mapa,
            text="Mapa de recorrido (CDMX)",
            font=("Arial", 15, "bold"),
            text_color="#10201B"
        ).pack(anchor="w", padx=15, pady=(12, 6))

        if tkintermapview is not None:
            mapa = tkintermapview.TkinterMapView(panel_mapa, corner_radius=10)
            mapa.pack(fill="both", expand=True, padx=12, pady=(0, 12))

            if coordenadas:
                lat_prom = sum(c[0] for c in coordenadas) / len(coordenadas)
                lon_prom = sum(c[1] for c in coordenadas) / len(coordenadas)
                mapa.set_position(lat_prom, lon_prom)
                mapa.set_zoom(12)

                for indice, (punto, (lat, lon)) in enumerate(
                    zip(ruta.puntos, coordenadas), start=1
                ):
                    mapa.set_marker(lat, lon, text=f"{indice}. {punto.nombre}")

                if len(coordenadas) >= 2:
                    mapa.set_path(coordenadas, color="#007A43", width=4)
            else:
                mapa.set_position(19.4326, -99.1332)
                mapa.set_zoom(11)
        else:
            ctk.CTkLabel(
                panel_mapa,
                text="Instala tkintermapview para ver el mapa interactivo.",
                font=("Arial", 13),
                text_color="#64748B"
            ).pack(expand=True)

    def mostrar_formulario_ruta(self):
        from tkinter import messagebox

        if not self.planificador.puntos:
            messagebox.showwarning(
                "Sin puntos",
                "Primero registra al menos un punto de recolección."
            )
            return

        self.ventana_ruta = ctk.CTkToplevel(self)
        self.ventana_ruta.title("Crear nueva ruta")
        self.ventana_ruta.geometry("480x560")
        self.ventana_ruta.resizable(False, False)
        self.ventana_ruta.grab_set()

        ctk.CTkLabel(
            self.ventana_ruta,
            text="Crear nueva ruta",
            font=("Arial", 22, "bold")
        ).pack(pady=(20, 15))

        self.nombre_ruta = ctk.CTkEntry(
            self.ventana_ruta,
            placeholder_text="Nombre de la ruta (ejemplo: Ruta Sur)",
            width=380
        )
        self.nombre_ruta.pack(pady=8)

        self.capacidad_ruta = ctk.CTkEntry(
            self.ventana_ruta,
            placeholder_text="Capacidad máx. del vehículo en kg (opcional, ej: 500)",
            width=380
        )
        self.capacidad_ruta.pack(pady=8)

        ctk.CTkLabel(
            self.ventana_ruta,
            text="Selecciona los puntos a incluir:",
            font=("Arial", 13, "bold"),
            text_color="#334155"
        ).pack(anchor="w", padx=50, pady=(12, 5))

        contenedor_checks = ctk.CTkScrollableFrame(
            self.ventana_ruta,
            width=360,
            height=210,
            fg_color="#F8FAFC"
        )
        contenedor_checks.pack(pady=5)

        self.checks_ruta = []
        for punto in self.planificador.puntos.values():
            var = ctk.IntVar(value=0)
            chk = ctk.CTkCheckBox(
                contenedor_checks,
                text=f"{punto.codigo} - {punto.nombre} ({punto.cantidad_total_kg():g} kg)",
                variable=var,
                font=("Arial", 13)
            )
            chk.pack(anchor="w", padx=10, pady=6)
            self.checks_ruta.append((punto.codigo, var))

        ctk.CTkButton(
            self.ventana_ruta,
            text="Guardar ruta",
            fg_color="#007A43",
            hover_color="#005C32",
            width=380,
            height=45,
            command=self.guardar_ruta
        ).pack(pady=18)

    def guardar_ruta(self):
        from tkinter import messagebox

        nombre = self.nombre_ruta.get().strip()
        codigos = [
            codigo for codigo, var in self.checks_ruta if var.get() == 1
        ]

        cap_texto = self.capacidad_ruta.get().strip()
        capacidad = None
        if cap_texto:
            try:
                capacidad = float(cap_texto.replace(",", "."))
            except ValueError:
                messagebox.showerror(
                    "Error",
                    "La capacidad máxima debe ser un número válido."
                )
                return

        try:
            ruta = self.planificador.crear_ruta(
                nombre,
                codigos,
                capacidad_max_kg=capacidad
            )
        except ValueError as error:
            messagebox.showerror("Error", str(error))
            return

        self.rutas.append(ruta)
        self.ventana_ruta.destroy()
        self.mostrar_rutas()

        messagebox.showinfo("Ruta creada", ruta.describir())
    def mostrar_reportes(self):
        for elemento in self.contenido.winfo_children():
            elemento.destroy()

        ctk.CTkLabel(
            self.contenido,
            text="Reportes",
            font=("Arial", 32, "bold"),
            text_color="#10201B"
        ).pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(
            self.contenido,
            text="Resumen de materiales por categoría y carga de rutas.",
            font=("Arial", 16),
            text_color="#64748B"
        ).pack(anchor="w", pady=(0, 20))

        # Tarjeta 1: Distribución por tipo de material
        panel_cat = ctk.CTkFrame(
            self.contenido,
            fg_color="white",
            corner_radius=12,
            border_width=1,
            border_color="#E2E8F0"
        )
        panel_cat.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(
            panel_cat,
            text="Distribución por tipo de material",
            font=("Arial", 16, "bold"),
            text_color="#10201B"
        ).pack(anchor="w", padx=20, pady=(15, 10))

        total_kg = sum(m["objeto"].cantidad_kg for m in self.materiales)
        categorias = ["Plástico", "Metal", "Papel", "Electrónico"]

        if total_kg == 0:
            ctk.CTkLabel(
                panel_cat,
                text="Aún no hay materiales registrados.",
                font=("Arial", 13),
                text_color="#64748B"
            ).pack(anchor="w", padx=20, pady=(0, 15))
        else:
            for cat in categorias:
                kg_cat = sum(
                    m["objeto"].cantidad_kg
                    for m in self.materiales
                    if m["objeto"].tipo_material() == cat
                )
                proporcion = kg_cat / total_kg
                porcentaje = proporcion * 100

                fila = ctk.CTkFrame(panel_cat, fg_color="transparent")
                fila.pack(fill="x", padx=20, pady=6)

                ctk.CTkLabel(
                    fila,
                    text=f"{cat}: {kg_cat:.2f} kg ({porcentaje:.1f}%)",
                    font=("Arial", 13),
                    text_color="#334155"
                ).pack(anchor="w")

                barra = ctk.CTkProgressBar(
                    fila,
                    progress_color="#007A43",
                    fg_color="#E2E8F0",
                    height=12
                )
                barra.pack(fill="x", pady=(4, 4))
                barra.set(proporcion)

            ctk.CTkLabel(
                panel_cat,
                text=f"Total acumulado: {total_kg:.2f} kg",
                font=("Arial", 13, "bold"),
                text_color="#087A53"
            ).pack(anchor="e", padx=20, pady=(8, 15))

        # Tarjeta 2: Resumen de rutas
        panel_rutas = ctk.CTkFrame(
            self.contenido,
            fg_color="white",
            corner_radius=12,
            border_width=1,
            border_color="#E2E8F0"
        )
        panel_rutas.pack(fill="x")

        ctk.CTkLabel(
            panel_rutas,
            text="Resumen de rutas generadas",
            font=("Arial", 16, "bold"),
            text_color="#10201B"
        ).pack(anchor="w", padx=20, pady=(15, 10))

        if not self.rutas:
            ctk.CTkLabel(
                panel_rutas,
                text="Aún no hay rutas creadas.",
                font=("Arial", 13),
                text_color="#64748B"
            ).pack(anchor="w", padx=20, pady=(0, 15))
        else:
            for ruta in self.rutas:
                ctk.CTkLabel(
                    panel_rutas,
                    text=f"• {ruta.describir()}",
                    font=("Arial", 13),
                    text_color="#334155",
                    wraplength=700,
                    justify="left"
                ).pack(anchor="w", padx=20, pady=(0, 8))
            ctk.CTkLabel(panel_rutas, text="").pack(pady=2)

    def mostrar_configuracion(self):
        from tkinter import messagebox

        for elemento in self.contenido.winfo_children():
            elemento.destroy()

        ctk.CTkLabel(
            self.contenido,
            text="Configuración",
            font=("Arial", 32, "bold"),
            text_color="#10201B"
        ).pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(
            self.contenido,
            text="Información del sistema y administración de datos temporales en memoria.",
            font=("Arial", 16),
            text_color="#64748B"
        ).pack(anchor="w", pady=(0, 20))

        # Tarjeta 1: Información del proyecto
        panel_info = ctk.CTkFrame(
            self.contenido,
            fg_color="white",
            corner_radius=12,
            border_width=1,
            border_color="#E2E8F0"
        )
        panel_info.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(
            panel_info,
            text="Acerca del proyecto",
            font=("Arial", 16, "bold"),
            text_color="#10201B"
        ).pack(anchor="w", padx=20, pady=(15, 8))

        detalles = (
            "Sistema: Planificador de Ruta de Reciclaje (ODS 12)\n"
            "Institución: Universidad del Valle de México — Campus San Rafael\n"
            "Almacenamiento: En memoria temporal (sin base de datos; se reinicia al cerrar)\n"
            "Equipo: Rafael Béjar Domínguez, Alejandro Gabriel Valdés San Juan y Santiago Vázquez López"
        )
        ctk.CTkLabel(
            panel_info,
            text=detalles,
            font=("Arial", 13),
            text_color="#475569",
            justify="left"
        ).pack(anchor="w", padx=20, pady=(0, 15))

        # Tarjeta 2: Acciones de demostración
        panel_acc = ctk.CTkFrame(
            self.contenido,
            fg_color="white",
            corner_radius=12,
            border_width=1,
            border_color="#E2E8F0"
        )
        panel_acc.pack(fill="x")

        ctk.CTkLabel(
            panel_acc,
            text="Herramientas de demostración",
            font=("Arial", 16, "bold"),
            text_color="#10201B"
        ).pack(anchor="w", padx=20, pady=(15, 10))

        fila_botones = ctk.CTkFrame(panel_acc, fg_color="transparent")
        fila_botones.pack(anchor="w", padx=20, pady=(0, 18))

        def cargar_demo():
            self.materiales = []
            self.planificador = PlanificadorRutas()
            self.rutas = []
            self.estado_paradas = {}

            p1 = PuntoRecoleccion("P001", "Centro Norte", "CDMX")
            p2 = PuntoRecoleccion("P002", "Parque Central", "CDMX")

            m1 = Plastico("Botellas PET", 15)
            m2 = Metal("Latas de aluminio", 8)
            m3 = Papel("Cartón", 12)
            m4 = Electronico("Cables", 2.5)

            p1.agregar_material(m1)
            p1.agregar_material(m2)
            p2.agregar_material(m3)
            p2.agregar_material(m4)

            self.planificador.registrar_punto(p1)
            self.planificador.registrar_punto(p2)

            self.materiales = [
                {"objeto": m1, "descripcion": "Envases reciclables"},
                {"objeto": m2, "descripcion": "Latas limpias"},
                {"objeto": m3, "descripcion": "Cajas dobladas"},
                {"objeto": m4, "descripcion": "Cableado en desuso"},
            ]

            ruta_demo = self.planificador.crear_ruta(
                "Ruta 1", ["P001", "P002"], capacidad_max_kg=50
            )
            self.rutas.append(ruta_demo)
            messagebox.showinfo(
                "Demo cargada",
                "Se cargaron 2 puntos, 4 materiales (37.5 kg) y 1 ruta de ejemplo."
            )
            self.mostrar_dashboard()

        def reiniciar_datos():
            self.materiales = []
            self.planificador = PlanificadorRutas()
            self.rutas = []
            self.estado_paradas = {}
            messagebox.showinfo(
                "Memoria reiniciada",
                "Se limpiaron todos los registros temporales."
            )
            self.mostrar_dashboard()

        ctk.CTkButton(
            fila_botones,
            text="Cargar datos de demostración",
            fg_color="#007A43",
            hover_color="#005C32",
            height=40,
            font=("Arial", 13, "bold"),
            command=cargar_demo
        ).pack(side="left", padx=(0, 12))

        ctk.CTkButton(
            fila_botones,
            text="Reiniciar datos en memoria",
            fg_color="#DC2626",
            hover_color="#B91C1C",
            height=40,
            font=("Arial", 13, "bold"),
            command=reiniciar_datos
        ).pack(side="left")


    def mostrar_materiales(self, filtro="Todos"):
        from datetime import datetime

        for elemento in self.contenido.winfo_children():
            elemento.destroy()

        ctk.CTkLabel(
            self.contenido,
            text="Materiales",
            font=("Arial", 32, "bold"),
            text_color="#10201B"
        ).pack(anchor="w", pady=(0, 8))

        ctk.CTkLabel(
            self.contenido,
            text="Administra los materiales reciclables y sus cantidades en kilogramos.",
            font=("Arial", 16),
            text_color="#64748B"
        ).pack(anchor="w")

        # Barra de filtros + botón agregar
        barra = ctk.CTkFrame(self.contenido, fg_color="transparent")
        barra.pack(fill="x", pady=(18, 12))

        filtros_frame = ctk.CTkFrame(barra, fg_color="transparent")
        filtros_frame.pack(side="left")

        for categoria in ["Todos", "Plástico", "Metal", "Papel", "Electrónico"]:
            activo = (categoria == filtro)
            ctk.CTkButton(
                filtros_frame,
                text=categoria,
                width=95,
                height=36,
                corner_radius=8,
                fg_color="#007A43" if activo else "white",
                hover_color="#005C32" if activo else "#E2E8F0",
                text_color="white" if activo else "#334155",
                border_width=0 if activo else 1,
                border_color="#CBD5E1",
                font=("Arial", 12, "bold" if activo else "normal"),
                command=lambda c=categoria: self.mostrar_materiales(c)
            ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            barra,
            text="+ Agregar material",
            font=("Arial", 14, "bold"),
            fg_color="#007A43",
            hover_color="#005C32",
            height=40,
            corner_radius=10,
            command=self.mostrar_formulario_material
        ).pack(side="right")

        # Tabla filtrada con fecha/hora y acciones
        tabla = ctk.CTkFrame(
            self.contenido,
            fg_color="white",
            corner_radius=10
        )
        tabla.pack(fill="x", pady=(8, 10))

        encabezados = [
            "Tipo", "Nombre", "Cantidad (kg)",
            "Descripción", "Última actualización", "Acciones"
        ]
        for columna, texto in enumerate(encabezados):
            ctk.CTkLabel(
                tabla,
                text=texto,
                font=("Arial", 13, "bold"),
                text_color="#10201B"
            ).grid(row=0, column=columna, padx=10, pady=15, sticky="w")
            tabla.grid_columnconfigure(columna, weight=1)

        filtrados = [
            m for m in self.materiales
            if filtro == "Todos" or m["objeto"].tipo_material() == filtro
        ]

        ahora = datetime.now().strftime("%d/%m/%Y %H:%M")
        for fila, material in enumerate(filtrados, start=1):
            obj = material["objeto"]
            if "fecha" not in material:
                material["fecha"] = ahora

            datos = [
                obj.tipo_material(),
                obj.nombre,
                f"{obj.cantidad_kg:g} kg",
                material["descripcion"],
                material["fecha"]
            ]
            for columna, valor in enumerate(datos):
                ctk.CTkLabel(
                    tabla,
                    text=valor,
                    font=("Arial", 12),
                    text_color="#475569",
                    wraplength=150
                ).grid(row=fila, column=columna, padx=10, pady=10, sticky="w")

            acciones = ctk.CTkFrame(tabla, fg_color="transparent")
            acciones.grid(row=fila, column=5, padx=10, pady=8, sticky="w")

            ctk.CTkButton(
                acciones,
                text="✏️",
                width=34,
                height=30,
                fg_color="#E2E8F0",
                hover_color="#CBD5E1",
                text_color="#1E293B",
                command=lambda m=material, f=filtro: self.editar_material(m, f)
            ).pack(side="left", padx=(0, 6))

            ctk.CTkButton(
                acciones,
                text="🗑️",
                width=34,
                height=30,
                fg_color="#FEE2E2",
                hover_color="#FECACA",
                text_color="#DC2626",
                command=lambda m=material, f=filtro: self.eliminar_material(m, f)
            ).pack(side="left")

    def editar_material(self, material, filtro="Todos"):
        from datetime import datetime
        from tkinter import messagebox

        obj = material["objeto"]
        ventana = ctk.CTkToplevel(self)
        ventana.title("Editar material")
        ventana.geometry("430x400")
        ventana.resizable(False, False)
        ventana.grab_set()

        ctk.CTkLabel(
            ventana,
            text=f"Editar {obj.tipo_material()}",
            font=("Arial", 22, "bold")
        ).pack(pady=(22, 18))

        entrada_nombre = ctk.CTkEntry(ventana, width=320)
        entrada_nombre.insert(0, obj.nombre)
        entrada_nombre.pack(pady=8)

        entrada_peso = ctk.CTkEntry(ventana, width=320)
        entrada_peso.insert(0, str(obj.cantidad_kg))
        entrada_peso.pack(pady=8)

        entrada_desc = ctk.CTkEntry(
            ventana,
            placeholder_text="Descripción",
            width=320
        )
        entrada_desc.insert(0, material["descripcion"])
        entrada_desc.pack(pady=8)

        def guardar_cambios():
            nuevo_nombre = entrada_nombre.get().strip()
            peso_txt = entrada_peso.get().strip()
            nueva_desc = entrada_desc.get().strip()

            try:
                nuevo_peso = float(peso_txt.replace(",", "."))
                if nuevo_peso <= 0:
                    raise ValueError("El peso debe ser mayor que cero.")
                obj.nombre = nuevo_nombre
                obj.cantidad_kg = nuevo_peso
            except (ValueError, TypeError) as error:
                messagebox.showerror("Error", str(error))
                return

            material["descripcion"] = nueva_desc
            material["fecha"] = datetime.now().strftime("%d/%m/%Y %H:%M")
            ventana.destroy()
            self.mostrar_materiales(filtro)

        ctk.CTkButton(
            ventana,
            text="Guardar cambios",
            fg_color="#007A43",
            hover_color="#005C32",
            width=320,
            height=42,
            command=guardar_cambios
        ).pack(pady=22)

    def eliminar_material(self, material, filtro="Todos"):
        from tkinter import messagebox

        obj = material["objeto"]
        confirmar = messagebox.askyesno(
            "Eliminar material",
            f"¿Seguro que deseas eliminar '{obj.nombre}' ({obj.cantidad_kg:g} kg)?"
        )
        if not confirmar:
            return

        if material in self.materiales:
            self.materiales.remove(material)

        for punto in self.planificador.puntos.values():
            if obj in punto._materiales:
                punto._materiales.remove(obj)

        self.mostrar_materiales(filtro)


    def mostrar_login(self):
        from tkinter import messagebox

        self.pantalla_login = ctk.CTkFrame(self, fg_color="white", corner_radius=0)
        self.pantalla_login.place(relx=0, rely=0, relwidth=1, relheight=1)

        # Panel izquierdo verde (estilo mockup)
        izq = ctk.CTkFrame(self.pantalla_login, fg_color="#063D2E", corner_radius=0)
        izq.place(relx=0, rely=0, relwidth=0.46, relheight=1)

        ctk.CTkLabel(
            izq,
            text="♻",
            font=("Arial", 72, "bold"),
            text_color="#4ADE80"
        ).pack(anchor="w", padx=45, pady=(90, 10))

        ctk.CTkLabel(
            izq,
            text="Un mejor\nmañana\nen ruta",
            font=("Arial", 40, "bold"),
            text_color="white",
            justify="left"
        ).pack(anchor="w", padx=45, pady=(0, 15))

        ctk.CTkLabel(
            izq,
            text="Organiza, optimiza y da un mejor\ndestino a los residuos.",
            font=("Arial", 16),
            text_color="#D1FAE5",
            justify="left"
        ).pack(anchor="w", padx=45)

        ctk.CTkLabel(
            izq,
            text="🌿 Ciudades más limpias, comunidades más fuertes.\nODS 12 • UVM Campus San Rafael",
            font=("Arial", 13),
            text_color="#A7F3D0",
            justify="left"
        ).pack(side="bottom", anchor="w", padx=45, pady=40)

        # Panel derecho blanco (formulario)
        der = ctk.CTkFrame(self.pantalla_login, fg_color="white", corner_radius=0)
        der.place(relx=0.46, rely=0, relwidth=0.54, relheight=1)

        caja = ctk.CTkFrame(der, fg_color="transparent")
        caja.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            caja,
            text="♻",
            font=("Arial", 54, "bold"),
            text_color="#007A43"
        ).pack(pady=(0, 8))

        ctk.CTkLabel(
            caja,
            text="Planificador de\nRuta de Reciclaje",
            font=("Arial", 28, "bold"),
            text_color="#10201B"
        ).pack(pady=(0, 6))

        ctk.CTkLabel(
            caja,
            text="Inicia sesión para gestionar puntos, materiales y rutas.",
            font=("Arial", 13),
            text_color="#64748B"
        ).pack(pady=(0, 25))

        correo = ctk.CTkEntry(
            caja,
            placeholder_text="Correo electrónico (ej: rafael@uvm.edu.mx)",
            width=340,
            height=42
        )
        correo.pack(pady=8)

        contrasena = ctk.CTkEntry(
            caja,
            placeholder_text="Contraseña",
            show="•",
            width=340,
            height=42
        )
        contrasena.pack(pady=8)

        def entrar():
            if not correo.get().strip() or not contrasena.get().strip():
                messagebox.showwarning(
                    "Campos vacíos",
                    "Ingresa un correo y contraseña para continuar."
                )
                return
            self.pantalla_login.destroy()

        ctk.CTkButton(
            caja,
            text="Iniciar sesión  →",
            fg_color="#007A43",
            hover_color="#005C32",
            width=340,
            height=45,
            corner_radius=10,
            font=("Arial", 15, "bold"),
            command=entrar
        ).pack(pady=(20, 12))

        ctk.CTkButton(
            caja,
            text="Entrar directo como demostración",
            fg_color="#F1F5F9",
            hover_color="#E2E8F0",
            text_color="#334155",
            width=340,
            height=38,
            corner_radius=10,
            font=("Arial", 13),
            command=self.pantalla_login.destroy
        ).pack(pady=(0, 15))

        ctk.CTkLabel(
            caja,
            text="Acceso local de demostración (sin base de datos)",
            font=("Arial", 11),
            text_color="#94A3B8"
        ).pack()                      

if __name__ == "__main__":
    app = AplicacionReciclaje()
    app.mainloop()
