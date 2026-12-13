-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 12-12-2026 a las 08:42:05
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `sistema_ofimática`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `auditoria`
--

CREATE TABLE `auditoria` (
  `id` int(11) NOT NULL,
  `fecha_hora` timestamp NOT NULL DEFAULT current_timestamp(),
  `usuario_afectado` varchar(100) NOT NULL,
  `accion` text NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `calificaciones`
--

CREATE TABLE `calificaciones` (
  `id` int(11) NOT NULL,
  `usuario_id` int(11) NOT NULL,
  `modulo` varchar(50) NOT NULL,
  `puntaje` int(11) NOT NULL,
  `total_preguntas` int(11) NOT NULL,
  `fecha_hora` timestamp NOT NULL DEFAULT current_timestamp(),
  `tipo_intento` varchar(20) DEFAULT 'practica'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `calificaciones`
--

INSERT INTO `calificaciones` (`id`, `usuario_id`, `modulo`, `puntaje`, `total_preguntas`, `fecha_hora`, `tipo_intento`) VALUES
(17, 9, 'Word', 10, 30, '2026-11-17 16:04:12', 'practica'),
(18, 9, 'Excel', 0, 30, '2026-11-17 16:04:12', 'practica'),
(19, 9, 'PowerPoint', 0, 20, '2026-11-17 16:04:12', 'practica'),
(20, 9, 'Atajos de Teclado', 0, 10, '2026-11-17 16:04:12', 'practica'),
(21, 9, 'Word', 0, 30, '2026-11-18 17:14:55', 'practica'),
(22, 9, 'Excel', 10, 30, '2026-11-18 17:14:55', 'practica'),
(23, 9, 'PowerPoint', 0, 20, '2026-11-18 17:14:55', 'practica'),
(24, 9, 'Atajos de Teclado', 0, 10, '2026-11-18 17:14:55', 'practica'),
(25, 12, 'Word', 20, 30, '2026-11-19 14:10:40', 'practica'),
(26, 12, 'Excel', 20, 30, '2026-11-19 14:10:40', 'practica'),
(27, 12, 'PowerPoint', 10, 20, '2026-11-19 14:10:40', 'practica'),
(28, 12, 'Atajos de Teclado', 0, 10, '2026-11-19 14:10:40', 'practica'),
(29, 9, 'Word', 20, 30, '2026-11-26 14:34:05', 'practica'),
(30, 9, 'Excel', 10, 30, '2026-11-26 14:34:05', 'practica'),
(31, 9, 'PowerPoint', 0, 20, '2026-11-26 14:34:05', 'practica'),
(32, 9, 'Atajos de Teclado', 0, 10, '2026-11-26 14:34:05', 'practica');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `clases`
--

CREATE TABLE `clases` (
  `id` int(11) NOT NULL,
  `titulo` varchar(150) NOT NULL,
  `tema` varchar(150) NOT NULL,
  `contenido_interactivo` text NOT NULL,
  `creado_por` varchar(100) NOT NULL,
  `fecha_creacion` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `clases`
--

INSERT INTO `clases` (`id`, `titulo`, `tema`, `contenido_interactivo`, `creado_por`, `fecha_creacion`) VALUES
(2, 'ejemplo', 'word', 'word\n\n[Imagen adjunta: C:/Users/famil/OneDrive/Escritorio/costo - beneficio/grafico_costo_beneficio.png]', 'admin', '2026-11-26 14:32:41');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `ejercicios_personalizados`
--

CREATE TABLE `ejercicios_personalizados` (
  `id` int(11) NOT NULL,
  `modulo` varchar(50) NOT NULL,
  `pregunta_o_problema` text NOT NULL,
  `respuesta_o_opciones` text NOT NULL,
  `creado_por` varchar(100) NOT NULL,
  `fecha_creacion` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `ejercicios_practica`
--

CREATE TABLE `ejercicios_practica` (
  `id` int(11) NOT NULL,
  `modulo` varchar(50) NOT NULL,
  `pregunta` text NOT NULL,
  `op_a` text NOT NULL,
  `op_b` text NOT NULL,
  `op_c` text NOT NULL,
  `op_d` text NOT NULL,
  `respuesta_correcta` varchar(5) NOT NULL,
  `tipo_ejercicio` varchar(30) DEFAULT 'seleccion',
  `respuesta_vf` varchar(5) DEFAULT NULL,
  `combinacion_teclas` varchar(50) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `ejercicios_practica`
--

INSERT INTO `ejercicios_practica` (`id`, `modulo`, `pregunta`, `op_a`, `op_b`, `op_c`, `op_d`, `respuesta_correcta`, `tipo_ejercicio`, `respuesta_vf`, `combinacion_teclas`) VALUES
(1, 'Word', '¿Qué combinación de teclas se utiliza por defecto para guardar un documento rápidamente en Word?', 'Ctrl + P', 'Ctrl + G (o Ctrl + S)', 'Ctrl + C', 'Ctrl + V', 'B', 'seleccion', NULL, NULL),
(2, 'Word', '¿Cuál es la pestaña principal en la cinta de opciones de Word para cambiar fuentes y tamaños?', 'Insertar', 'Diseño', 'Inicio', 'Vista', 'C', 'seleccion', NULL, NULL),
(3, 'Word', '¿Para qué sirve principalmente la herramienta de \'Correspondencia\' en Word?', 'Para enviar correos automáticos', 'Para crear cartas masivas combinando bases de datos', 'Para revisar ortografía', 'Para insertar gráficos', 'B', 'seleccion', NULL, NULL),
(4, 'Excel', '¿Cómo debe iniciar obligatoriamente toda fórmula o función matemática en una celda de Excel?', 'Asterisco (*)', 'Signo de interrogación (?)', 'Signo igual (=)', 'Letra F', 'C', 'seleccion', NULL, NULL),
(5, 'Excel', '¿Cuál es la sintaxis correcta de la función SUMA para sumar el rango desde A1 hasta A10?', 'SUMAR(A1-A10)', 'SUMA(A1:A10)', 'TOTAL(A1..A10)', 'ADD(A1,A10)', 'B', 'seleccion', NULL, NULL),
(6, 'Excel', '¿Cómo se le denomina en Excel a una celda con referencia fija que no cambia al ser copiada (ej. $A$1)?', 'Referencia Absoluta', 'Referencia Relativa', 'Celda Dinámica', 'Variable Global', 'A', 'seleccion', NULL, NULL),
(7, 'PowerPoint', '¿Qué tecla de función se utiliza para iniciar una presentación de diapositivas desde la primera página?', 'F1', 'F4', 'F12', 'F5', 'D', 'seleccion', NULL, NULL),
(8, 'PowerPoint', '¿Cómo se le llama al efecto visual que ocurre al pasar de una diapositiva a otra?', 'Animación', 'Transición', 'Efecto de texto', 'Desplazamiento', 'B', 'seleccion', NULL, NULL),
(13, 'Atajos de Teclado', 'a', '', '', '', '', '', 'teclas', '', 'ctrl + s');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `estudiante_practica_estado`
--

CREATE TABLE `estudiante_practica_estado` (
  `id` int(11) NOT NULL,
  `usuario_id` int(11) NOT NULL,
  `practica_id` int(11) NOT NULL,
  `estado` varchar(20) DEFAULT 'completado'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `roles`
--

CREATE TABLE `roles` (
  `id` int(11) NOT NULL,
  `nombre` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `roles`
--

INSERT INTO `roles` (`id`, `nombre`) VALUES
(1, 'Estudiante'),
(2, 'Administrador'),
(3, 'Control de Estudio'),
(4, 'Súper Usuario');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuarios`
--

CREATE TABLE `usuarios` (
  `id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `correo` varchar(100) NOT NULL,
  `clave` varchar(100) NOT NULL,
  `rol_id` int(11) NOT NULL,
  `activo` tinyint(1) DEFAULT 1,
  `cedula` varchar(20) DEFAULT 'N/D',
  `año` varchar(10) DEFAULT 'N/D',
  `seccion` varchar(10) DEFAULT 'N/D'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `usuarios`
--

INSERT INTO `usuarios` (`id`, `nombre`, `correo`, `clave`, `rol_id`, `activo`, `cedula`, `año`, `seccion`) VALUES
(1, 'Super Admin', 'su', '1', 4, 1, 'N/D', 'N/D', 'N/D'),
(8, 'admin', 'admin@gmail.com', '1', 2, 1, 'N/D', 'N/D', 'N/D'),
(9, 'edu', '1', '1', 1, 1, 'N/D', 'N/D', 'N/D'),
(11, 'control', '2', '1', 3, 1, 'N/D', 'N/D', 'N/D'),
(12, 'eduu', 'edu1', '1', 1, 1, '32458190', '5to año', 'B');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `videos_clases`
--

CREATE TABLE `videos_clases` (
  `id` int(11) NOT NULL,
  `titulo` varchar(200) NOT NULL,
  `categoria` enum('Word','Excel','PowerPoint') NOT NULL,
  `archivo` varchar(255) NOT NULL,
  `creado_por` varchar(120) NOT NULL,
  `usuario_id` int(11) DEFAULT NULL,
  `fecha_hora` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `auditoria`
--
ALTER TABLE `auditoria`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `calificaciones`
--
ALTER TABLE `calificaciones`
  ADD PRIMARY KEY (`id`),
  ADD KEY `usuario_id` (`usuario_id`);

--
-- Indices de la tabla `clases`
--
ALTER TABLE `clases`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `ejercicios_personalizados`
--
ALTER TABLE `ejercicios_personalizados`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `ejercicios_practica`
--
ALTER TABLE `ejercicios_practica`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `estudiante_practica_estado`
--
ALTER TABLE `estudiante_practica_estado`
  ADD PRIMARY KEY (`id`),
  ADD KEY `usuario_id` (`usuario_id`),
  ADD KEY `practica_id` (`practica_id`);

--
-- Indices de la tabla `roles`
--
ALTER TABLE `roles`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `correo` (`correo`),
  ADD KEY `rol_id` (`rol_id`);

--
-- Indices de la tabla `videos_clases`
--
ALTER TABLE `videos_clases`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_categoria` (`categoria`),
  ADD KEY `fk_videos_usuario` (`usuario_id`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `auditoria`
--
ALTER TABLE `auditoria`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=366;

--
-- AUTO_INCREMENT de la tabla `calificaciones`
--
ALTER TABLE `calificaciones`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=33;

--
-- AUTO_INCREMENT de la tabla `clases`
--
ALTER TABLE `clases`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT de la tabla `ejercicios_personalizados`
--
ALTER TABLE `ejercicios_personalizados`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT de la tabla `ejercicios_practica`
--
ALTER TABLE `ejercicios_practica`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=14;

--
-- AUTO_INCREMENT de la tabla `estudiante_practica_estado`
--
ALTER TABLE `estudiante_practica_estado`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=67;

--
-- AUTO_INCREMENT de la tabla `roles`
--
ALTER TABLE `roles`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- AUTO_INCREMENT de la tabla `videos_clases`
--
ALTER TABLE `videos_clases`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `calificaciones`
--
ALTER TABLE `calificaciones`
  ADD CONSTRAINT `calificaciones_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`) ON DELETE CASCADE;

--
-- Filtros para la tabla `estudiante_practica_estado`
--
ALTER TABLE `estudiante_practica_estado`
  ADD CONSTRAINT `estudiante_practica_estado_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `estudiante_practica_estado_ibfk_2` FOREIGN KEY (`practica_id`) REFERENCES `ejercicios_practica` (`id`) ON DELETE CASCADE;

--
-- Filtros para la tabla `usuarios`
--
ALTER TABLE `usuarios`
  ADD CONSTRAINT `usuarios_ibfk_1` FOREIGN KEY (`rol_id`) REFERENCES `roles` (`id`);

--
-- Filtros para la tabla `videos_clases`
--
ALTER TABLE `videos_clases`
  ADD CONSTRAINT `fk_videos_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`) ON DELETE SET NULL ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
