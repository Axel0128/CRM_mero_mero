-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 30-11-2026 a las 18:35:47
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
-- Base de datos: `crm_ccie`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `clientes`
--

CREATE TABLE `clientes` (
  `id` int(11) NOT NULL,
  `numero_alumno` varchar(50) NOT NULL,
  `nombre` varchar(255) NOT NULL,
  `telefono` varchar(50) DEFAULT NULL,
  `correo` varchar(255) DEFAULT NULL,
  `direccion` text DEFAULT NULL,
  `fecha_nacimiento` date DEFAULT NULL,
  `edad` int(11) DEFAULT NULL,
  `grado_estudios` varchar(100) DEFAULT NULL,
  `rfc` varchar(50) DEFAULT NULL,
  `vendedor_id` int(11) DEFAULT NULL,
  `prospecto_id` int(11) DEFAULT NULL,
  `fecha_conversion` timestamp NOT NULL DEFAULT current_timestamp(),
  `tipo_cliente` varchar(100) DEFAULT 'No Asociado',
  `numero_seccion` varchar(100) DEFAULT NULL,
  `nombre_seccion` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `clientes`
--

INSERT INTO `clientes` (`id`, `numero_alumno`, `nombre`, `telefono`, `correo`, `direccion`, `fecha_nacimiento`, `edad`, `grado_estudios`, `rfc`, `vendedor_id`, `prospecto_id`, `fecha_conversion`, `tipo_cliente`, `numero_seccion`, `nombre_seccion`) VALUES
(1, 'A-2026-0001', 'ijh0u9hb', 'komoo', 'plkmoknoijpin', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-12 18:49:25', 'No Asociado', NULL, NULL),
(2, 'A-2026-0002', 'mjjuhoij', 'hbuho', 'ubuhi', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-12 18:49:34', 'No Asociado', NULL, NULL),
(3, 'A-2026-0003', 'jbuohk', 'uhbk', 'hbjuhvjgtf', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-12 18:49:39', 'No Asociado', NULL, NULL),
(4, 'A-2026-0004', 'jbhguyGY', 'GV', 'YUHGV', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-12 18:49:43', 'No Asociado', NULL, NULL),
(5, 'A-2026-0005', 'huguy', 'b', 'uhb', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-12 20:25:28', 'No Asociado', NULL, NULL),
(6, 'A-2026-0006', 'jkjjk', 'hbh', '', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-12 20:31:28', 'No Asociado', NULL, NULL),
(7, 'A-2026-0007', 'hu', 'ujib', 'hjuhb', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-12 20:31:33', 'No Asociado', NULL, NULL),
(8, 'A-2026-0008', 'prueba afiliado', '', '', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-12 20:33:49', 'No Asociado', NULL, NULL),
(9, 'A-2026-0009', 'kjjo', 'ijhb', 'jibhji', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-13 19:51:32', 'No Asociado', NULL, NULL),
(15, 'A-2026-0010', 'marco afiliado', '', '', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-13 22:48:51', 'No Asociado', NULL, NULL),
(16, 'A-2026-0011', 'marco asociado', '', '', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-13 22:48:55', 'No Asociado', NULL, NULL),
(17, 'A-2026-0012', 'marco no asociado', 'jn', '', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-13 22:49:00', 'No Asociado', NULL, NULL),
(18, 'A-2026-0013', 'marco ccie', '', '', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-13 22:49:03', 'No Asociado', NULL, NULL),
(19, 'A-2026-0014', 'Axel', '5214632597', '', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-13 23:10:57', 'No Asociado', NULL, NULL),
(20, 'A-2026-0015', 'niga', '', '', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-13 23:42:46', 'No Asociado', NULL, NULL),
(21, 'A-2026-0016', 'axel', '2315649875', 'axf2p@gmail.com', NULL, NULL, 26, 'Principiante 1-5 años', NULL, 2, NULL, '2026-10-13 23:45:55', 'No Asociado', NULL, NULL),
(22, 'A-2026-0017', 'ccie', 'on', '', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-14 15:13:09', 'No Asociado', NULL, NULL),
(23, 'A-2026-0018', 'jacky', 'jn', 'hnhb', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-15 04:13:13', 'No Asociado', NULL, NULL),
(24, 'A-2026-0019', 'jacky', 'uiji', 'in', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-15 04:13:17', 'No Asociado', NULL, NULL),
(25, 'A-2026-0020', 'jacky', '', 'jmnji', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-15 04:13:22', 'No Asociado', NULL, NULL),
(26, 'A-2026-0021', 'jacky', 'uh', 'hubhbu', NULL, NULL, NULL, 'Sin experiencia', NULL, 2, NULL, '2026-10-15 04:13:27', 'No Asociado', NULL, NULL),
(27, 'A-2026-0022', 'jacky ccie njknjj jk', '', '', '', NULL, NULL, 'Sin experiencia', '', 2, 32, '2026-10-15 04:39:30', 'CCIE', NULL, NULL),
(28, 'A-2026-0023', 'jacky no asociado njj njn', '', '', '', NULL, NULL, 'Sin experiencia', '', 2, 31, '2026-10-15 04:39:35', 'No Asociado', NULL, NULL),
(29, 'A-2026-0024', 'jacky asociado jijh ij', 'jnn', '', '', NULL, NULL, 'Sin experiencia', '', 2, 30, '2026-10-15 04:39:38', 'Asociado', NULL, NULL),
(30, 'A-2026-0025', 'jacky afiliado jijni jijji', '', '', '', NULL, NULL, 'Sin experiencia', '', 2, 29, '2026-10-15 04:39:41', 'Afiliado', NULL, NULL),
(31, 'A-2026-0026', 'Axel ccie nji nn', 'in', '', '', NULL, NULL, 'Sin experiencia', '', 3, 36, '2026-10-15 04:59:29', 'CCIE', '', ''),
(32, 'A-2026-0027', 'axel no asociado nnbj un nj', '', '', '', NULL, NULL, 'Sin experiencia', '', 3, 35, '2026-10-15 04:59:37', 'No Asociado', '', ''),
(33, 'A-2026-0028', 'axel afiliado jjijnjjn nin', '', '', '', NULL, NULL, 'Sin experiencia', '', 3, 34, '2026-10-15 05:12:25', 'Afiliado', '6 - PACÍFICO NORTE', 'LOS MOCHIS'),
(34, 'A-2026-0029', 'wazaa mkwnwn jin', 'jin', '', '', NULL, NULL, 'Sin experiencia', '', 2, 37, '2026-10-15 05:14:00', 'Afiliado', '10 - OCCIDENTE', 'MANZANILLO - COSTALEGRE'),
(35, 'A-2026-0030', 'uhuh hopj k´lp,', 'p+l', '´p+lp,', 'p+mnij', NULL, NULL, 'Sin experiencia', '', 1, 6, '2026-10-20 19:57:56', 'Asociado', '', ''),
(36, 'A-2026-0031', 'luis kmkni niji', 'jij', 'ijijnji', '', NULL, NULL, 'Sin experiencia', '', 2, 48, '2026-10-26 19:33:20', 'Afiliado', '4 - NORTE NORESTE', 'MONTERREY'),
(37, 'A-2026-0032', 'LUisa iji jiji', 'jij', 'iji', 'ij', NULL, NULL, 'Sin experiencia', '', 2, 49, '2026-10-29 06:07:31', 'Asociado', '5 - REGIÓN 5', 'SALTILLO');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `cursos`
--

CREATE TABLE `cursos` (
  `id` int(11) NOT NULL,
  `nombre` varchar(255) NOT NULL,
  `descripcion` text DEFAULT NULL,
  `tipo` varchar(100) DEFAULT NULL,
  `costo_afiliado` double DEFAULT NULL,
  `duracion` varchar(100) DEFAULT NULL,
  `certificacion_conocer` tinyint(1) DEFAULT 0,
  `costo_asociado` double DEFAULT 0,
  `costo_no_asociado` double DEFAULT 0,
  `costo_ccie` double DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `cursos`
--

INSERT INTO `cursos` (`id`, `nombre`, `descripcion`, `tipo`, `costo_afiliado`, `duracion`, `certificacion_conocer`, `costo_asociado`, `costo_no_asociado`, `costo_ccie`) VALUES
(13, 'Inmobiliaria compartida', 'curso de inmobiliaria', 'Curso', 5000, '52 hrs', 1, 4000, 3000, 2000),
(14, 'ncjsdbjeb', 'ijj', 'Curso', 9000, '4 hrs', 0, 8000, 8500, 6000);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `cursos_tomados`
--

CREATE TABLE `cursos_tomados` (
  `id` int(11) NOT NULL,
  `cliente_id` int(11) NOT NULL,
  `curso_id` int(11) NOT NULL,
  `fecha_inicio` date DEFAULT NULL,
  `fecha_termino` date DEFAULT NULL,
  `estatus` varchar(50) DEFAULT 'En curso'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `prospectos`
--

CREATE TABLE `prospectos` (
  `id` int(11) NOT NULL,
  `nombre` varchar(255) NOT NULL,
  `apellido_paterno` varchar(255) NOT NULL,
  `apellido_materno` varchar(255) DEFAULT NULL,
  `telefono` varchar(50) DEFAULT NULL,
  `correo` varchar(255) DEFAULT NULL,
  `direccion` text DEFAULT NULL,
  `fecha_nacimiento` date DEFAULT NULL,
  `edad` int(11) DEFAULT NULL,
  `grado_estudios` varchar(100) DEFAULT NULL,
  `rfc` varchar(50) DEFAULT NULL,
  `vendedor_id` int(11) DEFAULT NULL,
  `tipo_prospecto` varchar(100) DEFAULT NULL,
  `numero_seccion` varchar(100) DEFAULT NULL,
  `nombre_seccion` varchar(100) DEFAULT NULL,
  `estado` varchar(50) DEFAULT 'Nuevo',
  `fecha_contacto` timestamp NULL DEFAULT NULL,
  `bitacora` text DEFAULT NULL,
  `puntuacion` int(11) DEFAULT 0,
  `fecha_registro` timestamp NOT NULL DEFAULT current_timestamp(),
  `eliminado_por` varchar(255) DEFAULT NULL,
  `fecha_papelera` datetime DEFAULT NULL,
  `motivo_papelera` text DEFAULT NULL,
  `estado_anterior` varchar(50) DEFAULT 'Nuevo',
  `fecha_proxima_accion` datetime DEFAULT NULL,
  `proxima_accion` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `prospectos`
--

INSERT INTO `prospectos` (`id`, `nombre`, `apellido_paterno`, `apellido_materno`, `telefono`, `correo`, `direccion`, `fecha_nacimiento`, `edad`, `grado_estudios`, `rfc`, `vendedor_id`, `tipo_prospecto`, `numero_seccion`, `nombre_seccion`, `estado`, `fecha_contacto`, `bitacora`, `puntuacion`, `fecha_registro`, `eliminado_por`, `fecha_papelera`, `motivo_papelera`, `estado_anterior`, `fecha_proxima_accion`, `proxima_accion`) VALUES
(1, 'jhvgfyGY', 'YGV', 'GY', 'VY', 'VY', 'VHUB', NULL, NULL, 'Sin experiencia', '', 1, 'Asociado', '', '', 'Nuevo', NULL, NULL, 0, '2026-10-12 18:45:52', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(2, 'huguy', 'hhguh', 'u', 'b', 'uhb', 'ub', NULL, NULL, 'Sin experiencia', '', 2, 'Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-12 18:46:42', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(3, 'jbhguyGY', 'GFY', 'GVY', 'GV', 'YUHGV', 'HUH', NULL, NULL, 'Sin experiencia', '', 2, 'Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-12 18:46:49', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(4, 'jbuohk', 'huohh', 'uhbuo', 'uhbk', 'hbjuhvjgtf', 'gyvcftgvgvghlkoñxplspw', NULL, NULL, 'Sin experiencia', '', 2, 'Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-12 18:47:00', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(5, 'mjjuhoij', 'hi', 'hihuh', 'hbuho', 'ubuhi', 'boh', NULL, NULL, 'Sin experiencia', '', 2, 'Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-12 18:48:40', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(6, 'uhuh', 'hopj', 'k´lp,', 'p+l', '´p+lp,', 'p+mnij', NULL, NULL, 'Sin experiencia', '', 1, 'Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-12 18:48:49', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(7, 'ijh0u9hb', 'oji', 'oo¿', 'komoo', 'plkmoknoijpin', 'pio', NULL, NULL, 'Sin experiencia', '', 2, 'Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-12 18:49:00', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(8, 'hu', 'uhb', 'ub', 'ujib', 'hjuhb', 'juibhj', NULL, NULL, 'Sin experiencia', 'h', 2, 'Afiliado', '3 - CHIHUAHUA', 'CD. CUAUHTÉMOC', 'Cerrado', NULL, NULL, 0, '2026-10-12 20:25:20', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(9, 'jkjjk', 'b', 'hb', 'hbh', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'CCIE', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-12 20:31:23', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(10, 'prueba afiliado', 'deiqnf', 'fjwjfj', '', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'Afiliado', '4 - NORTE NORESTE', 'NUEVO LAREDO', 'Cerrado', NULL, NULL, 0, '2026-10-12 20:33:45', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(11, 'kjjo', 'jb', 'ijhb', 'ijhb', 'jibhji', '', NULL, NULL, 'Sin experiencia', '', 2, 'Afiliado', '2 - SONORA CENTRO', 'NOGALES', 'Cerrado', NULL, NULL, 0, '2026-10-13 19:51:04', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(12, 'marco', 'marco', 'marco', 'jiuh8h', 'u', '', NULL, NULL, 'Sin experiencia', '', 2, 'No Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-13 19:53:33', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(13, 'marco afiliado', 'jklm', 'mkni', '', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'Afiliado', '7 - CENTRAL', 'ZACATECAS', 'Cerrado', NULL, NULL, 0, '2026-10-13 19:55:17', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(14, 'Marco asociado', 'l', 'l', 'l', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-13 19:56:38', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(15, 'marco ccie', 'lkokok', 'momo', '', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'CCIE', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-13 19:57:14', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(16, 'marco no asociado', 'djkaj', 'jikjdi', '', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'No Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-13 20:56:34', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(17, 'marco afiliado', 'cjiwnfie', 'wazzazaza', '', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'Afiliado', '2 - SONORA CENTRO', 'HERMOSILLO', 'Cerrado', NULL, NULL, 0, '2026-10-13 22:48:03', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(18, 'marco asociado', 'njn', 'jjiji', '', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-13 22:48:19', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(19, 'marco no asociado', 'ndiwnij', 'ini|iin|ji', 'jn', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'No Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-13 22:48:31', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(20, 'marco ccie', 'knkn', 'inin', '', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'CCIE', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-13 22:48:41', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(21, 'Axel', 'Asociado', '', '5214632597', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-13 23:10:38', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(22, 'niga', 'ccie', '', '', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'CCIE', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-13 23:42:38', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(23, 'axel', 'nigga', 'niger', '2315649875', 'axf2p@gmail.com', 'mi casa wei', '0000-00-00', 26, 'Principiante 1-5 años', 'asdfghjkljhgfdsfghjk', 2, 'Afiliado', '15 - ESTADO DE MÉXICO', 'VALLE DE BRAVO', 'Cerrado', NULL, NULL, 0, '2026-10-13 23:45:45', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(24, 'ccie', 'mjn', 'oinjo', 'on', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'CCIE', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-14 15:13:04', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(25, 'jacky', 'afiliado', 'bhub', 'uh', 'hubhbu', '', NULL, NULL, 'Sin experiencia', '', 2, 'Afiliado', '3 - CHIHUAHUA', 'HIDALGO DEL PARRAL', 'Cerrado', NULL, NULL, 0, '2026-10-15 04:12:17', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(26, 'jacky', 'asociado', 'mdnqn', '', 'jmnji', '', NULL, NULL, 'Sin experiencia', '', 2, 'Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-15 04:12:35', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(27, 'jacky', 'no asociado', 'ji', 'uiji', 'in', 'jin', NULL, NULL, 'Sin experiencia', '', 2, 'No Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-15 04:12:48', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(28, 'jacky', 'ccie', 'mjj', 'jn', 'hnhb', 'j', NULL, NULL, 'Sin experiencia', '', 2, 'CCIE', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-15 04:12:59', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(29, 'jacky afiliado', 'jijni', 'jijji', '', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'Afiliado', '8 - QUERÉTARO', 'SAN JUAN DEL RÍO', 'Cerrado', NULL, NULL, 0, '2026-10-15 04:38:07', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(30, 'jacky asociado', 'jijh', 'ij', 'jnn', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-15 04:38:20', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(31, 'jacky no asociado', 'njj', 'njn', '', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'No Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-15 04:38:35', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(32, 'jacky ccie', 'njknjj', 'jk', '', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'CCIE', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-15 04:38:50', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(33, 'axel asociado', 'nubuub', 'njnn', '', '', '', NULL, NULL, 'Sin experiencia', '', 3, 'Asociado', '', '', 'Nuevo', NULL, NULL, 85, '2026-10-15 04:57:55', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(34, 'axel afiliado', 'jjijnjjn', 'nin', '', '', '', NULL, NULL, 'Sin experiencia', '', 3, 'Afiliado', '6 - PACÍFICO NORTE', 'LOS MOCHIS', 'Cerrado', NULL, NULL, 10, '2026-10-15 04:58:16', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(35, 'axel no asociado', 'nnbj un', 'nj', '', '', '', NULL, NULL, 'Sin experiencia', '', 3, 'No Asociado', '', '', 'Cerrado', NULL, NULL, 30, '2026-10-15 04:58:30', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(36, 'Axel ccie', 'nji', 'nn', 'in', '', '', NULL, NULL, 'Sin experiencia', '', 3, 'CCIE', '', '', 'Cerrado', NULL, NULL, 50, '2026-10-15 04:58:43', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(37, 'wazaa', 'mkwnwn', 'jin', 'jin', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'Afiliado', '10 - OCCIDENTE', 'MANZANILLO - COSTALEGRE', 'Cerrado', NULL, NULL, 75, '2026-10-15 05:01:02', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(38, 'niga', 'jiiji', 'ji', 'jijiji', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-15 05:11:50', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(39, 'waza', 'waza', '', '', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'CCIE', '', '', 'Papelera', NULL, NULL, 0, '2026-10-16 04:49:07', 'Axel RIvera (asesor)', '2026-10-15 23:10:07', 'No contesta', 'Nuevo', NULL, NULL),
(41, 'ben 10', 'njdn|k', '', '', '', '', NULL, NULL, 'Sin experiencia', '', 3, 'CCIE', '', '', 'Papelera', NULL, NULL, 0, '2026-10-16 05:12:34', 'Jacky (asesor)', '2026-10-15 23:12:41', 'no se', 'Nuevo', NULL, NULL),
(42, 'nuga men', 'niga', 'xd', 'jjijijij', 'ijj', 'ijijij', '0000-00-00', 3, 'Sin experiencia', 'kjifuhwejofn', 1, 'No Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-20 19:31:05', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(43, 'njhuhvuhvgu', 'hubbuuju', 'bhujhb', 'ujhbujuhbj', 'injojn', '', NULL, NULL, 'Sin experiencia', '', 2, 'No Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-20 19:38:56', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(44, 'huhbh', 'buhb', 'hhb', 'hhb', 'uhb', 'hjubhujh bhji', NULL, NULL, 'Sin experiencia', '', 2, 'No Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-20 19:39:09', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(45, 'jh', 'ujhbu', 'ihbuuh', 'bubujbjhi', 'nji', '', NULL, NULL, 'Sin experiencia', '', 2, 'No Asociado', '', '', 'Cerrado', NULL, NULL, 0, '2026-10-20 19:39:22', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(47, 'ijhui', 'hhb', 'hih', 'bhhih', 'jbhijj', '', NULL, NULL, 'Sin experiencia', '', 2, 'No Asociado', '', '', 'Nuevo', NULL, NULL, 0, '2026-10-20 19:47:12', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(48, 'luis', 'kmkni', 'niji', 'jij', 'ijijnji', '', NULL, NULL, 'Sin experiencia', '', 2, 'Afiliado', '4 - NORTE NORESTE', 'MONTERREY', 'Cerrado', NULL, NULL, 0, '2026-10-26 19:33:12', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(49, 'LUisa', 'iji', 'jiji', 'jij', 'iji', 'ij', NULL, NULL, 'Sin experiencia', '', 2, 'Asociado', '5 - REGIÓN 5', 'SALTILLO', 'Cerrado', NULL, NULL, 0, '2026-10-29 06:07:25', NULL, NULL, NULL, 'Nuevo', NULL, NULL),
(50, 'papa', 'knjn', 'inj', 'iin', '', '', NULL, NULL, 'Sin experiencia', '', 2, 'Asociado', '3 - CHIHUAHUA', 'HIDALGO DEL PARRAL', 'En seguimiento', NULL, '[29/10/2026 23:22] Interes en curso de infonavit | ➡️ Próxima acción: WhatsApp (30/10/2026 - 13:30 h.)', 0, '2026-10-30 05:13:42', NULL, NULL, NULL, 'Nuevo', '2026-10-30 13:30:00', 'WhatsApp'),
(51, 'cacaij', 'iji', 'ji', 'ji', 'jij', '', NULL, NULL, 'Sin experiencia', '', 2, 'Afiliado', '4 - NORTE NORESTE', 'MONTERREY', 'En seguimiento', NULL, '[03/11/2026 14:00] de caca | ➡️ Próxima acción: Llamar (03/11/2026 - 16:00 h.)', 0, '2026-11-03 20:00:10', NULL, NULL, NULL, 'Nuevo', '2026-11-03 16:00:00', 'Llamar');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuarios`
--

CREATE TABLE `usuarios` (
  `id` int(11) NOT NULL,
  `nombre` varchar(255) NOT NULL,
  `email` varchar(255) NOT NULL,
  `contrasena` varchar(255) NOT NULL,
  `perfil` varchar(50) NOT NULL,
  `meta_ventas` double DEFAULT 0,
  `fecha_registro` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `usuarios`
--

INSERT INTO `usuarios` (`id`, `nombre`, `email`, `contrasena`, `perfil`, `meta_ventas`, `fecha_registro`) VALUES
(1, 'Administrador', 'admin@ccie.com', 'admin123', 'administrador', 0, '2026-10-12 18:44:55'),
(2, 'Axel RIvera', 'axfrp05@ccie.com', '123456', 'asesor', 0, '2026-10-12 18:45:34'),
(3, 'Jacky', 'Jacky@ccie.com', '123', 'asesor', 0, '2026-10-15 04:57:09'),
(4, 'erick', 'erick@ccie.com', '123456', 'directivo', 0, '2026-10-20 22:04:10');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `ventas`
--

CREATE TABLE `ventas` (
  `id` int(11) NOT NULL,
  `cliente_id` int(11) NOT NULL,
  `curso_id` int(11) NOT NULL,
  `vendedor_id` int(11) NOT NULL,
  `fecha_venta` timestamp NOT NULL DEFAULT current_timestamp(),
  `monto` double DEFAULT NULL,
  `descuento` varchar(50) DEFAULT 'Sin descuento'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `clientes`
--
ALTER TABLE `clientes`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `numero_alumno` (`numero_alumno`),
  ADD KEY `vendedor_id` (`vendedor_id`),
  ADD KEY `prospecto_id` (`prospecto_id`);

--
-- Indices de la tabla `cursos`
--
ALTER TABLE `cursos`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `cursos_tomados`
--
ALTER TABLE `cursos_tomados`
  ADD PRIMARY KEY (`id`),
  ADD KEY `cliente_id` (`cliente_id`),
  ADD KEY `curso_id` (`curso_id`);

--
-- Indices de la tabla `prospectos`
--
ALTER TABLE `prospectos`
  ADD PRIMARY KEY (`id`),
  ADD KEY `vendedor_id` (`vendedor_id`);

--
-- Indices de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `email` (`email`);

--
-- Indices de la tabla `ventas`
--
ALTER TABLE `ventas`
  ADD PRIMARY KEY (`id`),
  ADD KEY `cliente_id` (`cliente_id`),
  ADD KEY `curso_id` (`curso_id`),
  ADD KEY `vendedor_id` (`vendedor_id`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `clientes`
--
ALTER TABLE `clientes`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=38;

--
-- AUTO_INCREMENT de la tabla `cursos`
--
ALTER TABLE `cursos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=15;

--
-- AUTO_INCREMENT de la tabla `cursos_tomados`
--
ALTER TABLE `cursos_tomados`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `prospectos`
--
ALTER TABLE `prospectos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=52;

--
-- AUTO_INCREMENT de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `ventas`
--
ALTER TABLE `ventas`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `clientes`
--
ALTER TABLE `clientes`
  ADD CONSTRAINT `clientes_ibfk_1` FOREIGN KEY (`vendedor_id`) REFERENCES `usuarios` (`id`),
  ADD CONSTRAINT `clientes_ibfk_2` FOREIGN KEY (`prospecto_id`) REFERENCES `prospectos` (`id`);

--
-- Filtros para la tabla `cursos_tomados`
--
ALTER TABLE `cursos_tomados`
  ADD CONSTRAINT `cursos_tomados_ibfk_1` FOREIGN KEY (`cliente_id`) REFERENCES `clientes` (`id`),
  ADD CONSTRAINT `cursos_tomados_ibfk_2` FOREIGN KEY (`curso_id`) REFERENCES `cursos` (`id`);

--
-- Filtros para la tabla `prospectos`
--
ALTER TABLE `prospectos`
  ADD CONSTRAINT `prospectos_ibfk_1` FOREIGN KEY (`vendedor_id`) REFERENCES `usuarios` (`id`);

--
-- Filtros para la tabla `ventas`
--
ALTER TABLE `ventas`
  ADD CONSTRAINT `ventas_ibfk_1` FOREIGN KEY (`cliente_id`) REFERENCES `clientes` (`id`),
  ADD CONSTRAINT `ventas_ibfk_2` FOREIGN KEY (`curso_id`) REFERENCES `cursos` (`id`),
  ADD CONSTRAINT `ventas_ibfk_3` FOREIGN KEY (`vendedor_id`) REFERENCES `usuarios` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
