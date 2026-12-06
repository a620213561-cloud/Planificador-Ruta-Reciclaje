
import customtkinter as ctk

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

    def mostrar_dashboard(self):
                # Limpiar el contenido anterior
        for elemento in self.contenido.winfo_children():
            elemento.destroy()

        self.titulo = ctk.CTkLabel(
            self.contenido,
            text="Dashboard",
            font=("Arial", 32, "bold"),
            text_color="#10201B"
        )
        self.titulo.pack(anchor="w")

        self.subtitulo = ctk.CTkLabel(
            self.contenido,
            text="Resumen general del sistema",
            font=("Arial", 16),
            text_color="#64748B"
        )
        self.subtitulo.pack(anchor="w", pady=(5, 25))

        # Contenedor de tarjetas de estadísticas
        self.tarjetas = ctk.CTkFrame(
            self.contenido,
            fg_color="transparent"
        )
        self.tarjetas.pack(fill="x", pady=(10, 20))

       
        # Calcular estadísticas usando los objetos del dominio POO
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
            tarjeta.grid(
                row=0,
                column=columna,
                padx=5,
                sticky="nsew"
            )

            ctk.CTkLabel(
                tarjeta,
                text=nombre,
                font=("Arial", 12),
                text_color="#475569",
                wraplength=150
            ).pack(padx=12, pady=(20, 8))

            ctk.CTkLabel(
                tarjeta,
                text=valor,
                font=("Arial", 27, "bold"),
                text_color="#087A53"
            ).pack(padx=12, pady=(0, 20))

            self.tarjetas.grid_columnconfigure(columna, weight=1)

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

        self.materiales.append({
            "objeto": material_obj,
            "descripcion": descripcion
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

        self.ubicacion_punto = ctk.CTkEntry(
            self.ventana_punto,
            placeholder_text="Ubicación (ejemplo: CDMX)",
            width=330
        )
        self.ubicacion_punto.pack(pady=10)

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

        encabezados = ["Nombre", "Recorrido (orden)", "Puntos", "Carga total (kg)"]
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
            datos = [
                ruta.nombre,
                recorrido,
                str(len(ruta.puntos)),
                f"{ruta.cantidad_total_kg():g} kg"
            ]
            for columna, valor in enumerate(datos):
                ctk.CTkLabel(
                    tabla,
                    text=valor,
                    font=("Arial", 12),
                    text_color="#475569",
                    wraplength=220
                ).grid(row=fila, column=columna, padx=12, pady=10, sticky="w")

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
        self.ventana_ruta.geometry("460x460")
        self.ventana_ruta.resizable(False, False)
        self.ventana_ruta.grab_set()

        ctk.CTkLabel(
            self.ventana_ruta,
            text="Crear nueva ruta",
            font=("Arial", 22, "bold")
        ).pack(pady=(25, 15))

        self.nombre_ruta = ctk.CTkEntry(
            self.ventana_ruta,
            placeholder_text="Nombre de la ruta (ejemplo: Ruta Sur)",
            width=350
        )
        self.nombre_ruta.pack(pady=10)

        self.codigos_ruta = ctk.CTkEntry(
            self.ventana_ruta,
            placeholder_text="Códigos en orden separados por coma (ej: P001, P002)",
            width=350
        )
        self.codigos_ruta.pack(pady=10)

        disponibles = ", ".join(
            f"{p.codigo} ({p.nombre})"
            for p in self.planificador.puntos.values()
        )
        ctk.CTkLabel(
            self.ventana_ruta,
            text=f"Puntos disponibles: {disponibles}",
            font=("Arial", 12),
            text_color="#64748B",
            wraplength=350
        ).pack(pady=(5, 15))

        ctk.CTkButton(
            self.ventana_ruta,
            text="Guardar ruta",
            fg_color="#007A43",
            hover_color="#005C32",
            width=350,
            height=45,
            command=self.guardar_ruta
        ).pack(pady=15)

    def guardar_ruta(self):
        from tkinter import messagebox

        nombre = self.nombre_ruta.get().strip()
        codigos = [
            c.strip()
            for c in self.codigos_ruta.get().split(",")
            if c.strip()
        ]

        try:
            ruta = self.planificador.crear_ruta(nombre, codigos)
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
if __name__ == "__main__":
    app = AplicacionReciclaje()
    app.mainloop()
