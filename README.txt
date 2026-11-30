# SISTEMA DE ABARROTES - EL BARATERO
VERSION 2.0

## DESCRIPCION
Sistema de escritorio para la administracion de un minisuper,
que permite controlar empleados, productos, inventario,
ventas y generar reportes mensuales.

## INTEGRANTES
- Burgos Orozco Yave
- Celestino Robles Gael
- Fernandez Calderon Sebastian
- Gurrola Mendoza Evelyn Esmeralda

## TECNOLOGIAS
- Python
- Tkinter
- MySQL
- XAMPP
- Pillow
- ReportLab
- Git y GitHub

## ARQUITECTURA
Modelo-Vista-Controlador (MVC).
Programacion orientada a objetos (POO).

## MODULOS
- Inicio de sesion por roles.
- CRUD de empleados.
- CRUD de productos.
- CRUD de ventas.
- Control de inventario.
- Reportes mensuales en PDF.
- Busqueda y filtrado de registros.
- Cancelacion de ventas y recuperacion de existencias.

## VALIDACIONES

### Empleados
- Validacion de campos obligatorios.
- Nombres y apellidos con letras y espacios.
- Numeros telefonicos de 10 digitos.
- Restriccion de caracteres en nombres de usuario.
- Validacion de contrasenas.

### Productos
- Codigos alfanumericos.
- Limites de caracteres.
- Seleccion de categorias.
- Precios positivos con un maximo de dos decimales.
- Existencias con numeros enteros no negativos.
- Restriccion de codigos duplicados.

### Ventas
- Validacion de cantidades enteras positivas.
- Verificacion de existencias disponibles.
- Validacion de subtotales y totales.
- Restriccion de ventas sin productos.
- Prevencion de cancelaciones duplicadas.
- Recuperacion de existencias al cancelar una venta.

## BASE DE DATOS
- Optimizacion de tipos de datos.
- Reduccion del tamaño de los campos.
- Implementacion de TINYINT, SMALLINT y MEDIUMINT.
- Uso de UNSIGNED para valores no negativos.
- Codigo de producto de tipo TEXT.
- Ajuste de precision en campos monetarios.
- Integridad referencial mediante llaves foraneas.

## INSTALACION
1. Instalar Python y XAMPP.
2. Instalar las dependencias:
   python -m pip install mysql-connector-python reportlab pillow
3. Iniciar MySQL en XAMPP.
4. Ejecutar bd.sql en phpMyAdmin para una instalacion nueva.
5. Crear las cuentas iniciales de acceso.
6. Ejecutar: python main.py

## CONTROL DE VERSIONES
- main: Sistema funcional original.
- test: Desarrollo de mejoras posteriores.

## VERSIONES

### v1.0 - Sistema funcional
- Implementacion de la arquitectura MVC.
- Conexion con MySQL.
- Inicio de sesion por roles.
- Administracion de empleados, productos y ventas.
- Generacion de reportes mensuales en PDF.

### v2.0 - Mejoras y validaciones
- Mejoras en la interfaz grafica.
- Optimizacion de la base de datos.
- Validaciones en formularios.
- Restricciones de entrada de datos.
- Mejoras en el control de inventario.
- Validacion de operaciones de venta.
- Actualizacion de la documentacion.