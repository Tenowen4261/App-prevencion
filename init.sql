-- Crear tabla usuarios
CREATE TABLE IF NOT EXISTS usuarios (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    correo VARCHAR(100) UNIQUE NOT NULL,
    contraseña VARCHAR(200) NOT NULL,
    rol VARCHAR(50) NOT NULL
);

-- Crear tabla reportes (simplificada, por si no existe)
CREATE TABLE IF NOT EXISTS reportes (
    id SERIAL PRIMARY KEY,
    usuario_id INT REFERENCES usuarios(id) ON DELETE CASCADE,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    latitud DOUBLE PRECISION NOT NULL,
    longitud DOUBLE PRECISION NOT NULL,
    tipo VARCHAR(100) NOT NULL,
    descripcion TEXT,
    foto VARCHAR(255)
);

-- Limpiar datos previos (opcional, solo en desarrollo)
TRUNCATE TABLE reportes RESTART IDENTITY CASCADE;
TRUNCATE TABLE usuarios RESTART IDENTITY CASCADE;

-- Insertar usuarios iniciales con contraseñas bcrypt
-- user123
-- admin123
INSERT INTO usuarios (nombre, correo, contraseña, rol) VALUES
('Admin', 'admin@example.com', '$2b$12$ryEzU7t9s6/uwzOVViQ8bOZIgkZRB7ZGNNHJnA7B.4RfKlJx5TDmW', 'admin');

-- mod123
INSERT INTO usuarios (nombre, correo, contraseña, rol) VALUES
('Moderador', 'mod@example.com', '$2b$12$D7k4PLe1qlTCTNr3Zl.n1OY/QX8CKM/JXfC6Xj8FwSoKzHR8.Qc6e', 'moderador');

-- user123
INSERT INTO usuarios (nombre, correo, contraseña, rol) VALUES
('Usuario', 'user@example.com', '$2b$12$VYEq63.p8SZm/FW4/bcv3ecvYCL/IdX7gdaZ8aeKZv2bhUX4oVsMO', 'usuario');


