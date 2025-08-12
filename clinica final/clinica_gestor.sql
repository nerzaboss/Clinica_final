-- Crear base de datos
CREATE DATABASE IF NOT EXISTS CLINICA;
USE CLINICA;

-- Crear tabla de Pacientes
CREATE TABLE PACIENTE (
    codigo INT AUTO_INCREMENT PRIMARY KEY,
    apellido VARCHAR(50) NOT NULL,
    nombre VARCHAR(50) NOT NULL,
    obra_social VARCHAR(50),
    numero_obra_social VARCHAR(20) UNIQUE,
    domicilio VARCHAR(100),
    telefono VARCHAR(20)
);

-- Crear tabla de Médicos
CREATE TABLE MEDICO (
    codigo INT AUTO_INCREMENT PRIMARY KEY,
    apellido VARCHAR(50) NOT NULL,
    nombre VARCHAR(50) NOT NULL,
    especialidad VARCHAR(50)
);

-- Crear tabla de Movimientos
CREATE TABLE MOVIMIENTOS (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo_paciente INT NOT NULL,
    codigo_medico INT NOT NULL,
    fecha_ingreso DATE,
    fecha_alta DATE,
    habitacion VARCHAR(10),
    cama VARCHAR(10),
    FOREIGN KEY (codigo_paciente) REFERENCES PACIENTE(codigo) ON DELETE CASCADE,
    FOREIGN KEY (codigo_medico) REFERENCES MEDICO(codigo) ON DELETE CASCADE
);

-- Insertar datos de prueba en PACIENTE
INSERT INTO PACIENTE (apellido, nombre, obra_social, numero_obra_social, domicilio, telefono) VALUES
('García', 'Juan', 'OSDE', '12345', 'Calle Falsa 123', '123456789'),
('López', 'María', 'Swiss Medical', '67890', 'Av. Siempre Viva 742', '987654321');

-- Insertar datos de prueba en MEDICO
INSERT INTO MEDICO (apellido, nombre, especialidad) VALUES
('Pérez', 'Ana', 'Cardiología'),
('Martínez', 'Carlos', 'Neurología');

-- Insertar datos de prueba en MOVIMIENTOS
INSERT INTO MOVIMIENTOS (codigo_paciente, codigo_medico, fecha_ingreso, fecha_alta, habitacion, cama) VALUES
(1, 1, '2025-08-01', NULL, '101', 'A'),
(2, 2, '2025-07-20', '2025-07-30', '102', 'B');
