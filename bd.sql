CREATE DATABASE IF NOT EXISTS minisuper;

USE minisuper;

-- TABLA DE EMPLEADOS

CREATE TABLE empleados (
    id_empleado TINYINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(40) NOT NULL,
    apellido VARCHAR(40) NOT NULL,
    telefono VARCHAR(10),
    usuario VARCHAR(25) NOT NULL UNIQUE,
    contrasena VARCHAR(255) NOT NULL,
    rol ENUM('admin', 'usuario') NOT NULL DEFAULT 'usuario',
    activo BOOLEAN DEFAULT TRUE
);

-- TABLA DE PRODUCTOS

CREATE TABLE productos (
    id_producto SMALLINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    codigo TEXT NOT NULL,
    nombre VARCHAR(60) NOT NULL,
    categoria VARCHAR(30) NOT NULL,
    precio DECIMAL(5,2) UNSIGNED NOT NULL,
    stock SMALLINT UNSIGNED NOT NULL DEFAULT 0,
    activo BOOLEAN DEFAULT TRUE,

    UNIQUE KEY codigo (codigo(50)),

    CHECK (precio >= 0),
    CHECK (stock >= 0)
);

-- TABLA DE VENTAS

CREATE TABLE ventas (
    id_venta MEDIUMINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    id_empleado TINYINT UNSIGNED NOT NULL,
    fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
    total DECIMAL(7,2) UNSIGNED NOT NULL,
    estado ENUM('activa', 'cancelada') DEFAULT 'activa',

    FOREIGN KEY (id_empleado)
        REFERENCES empleados(id_empleado)
);

-- TABLA DE DETALLE DE VENTAS

CREATE TABLE detalle_ventas (
    id_detalle MEDIUMINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    id_venta MEDIUMINT UNSIGNED NOT NULL,
    id_producto SMALLINT UNSIGNED NOT NULL,
    cantidad SMALLINT UNSIGNED NOT NULL,
    precio_unitario DECIMAL(5,2) UNSIGNED NOT NULL,
    subtotal DECIMAL(7,2) UNSIGNED NOT NULL,

    CHECK (cantidad > 0),

    FOREIGN KEY (id_venta)
        REFERENCES ventas(id_venta),

    FOREIGN KEY (id_producto)
        REFERENCES productos(id_producto)
);