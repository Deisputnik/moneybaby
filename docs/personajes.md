# Pompi y la Pandilla Burbuja

Serie elegida el 12/12/2026. **Diseño v2 del 13/12/2026**: ampliado de bebés (0-2 años) a **3-5 años**. Misma familia de burbujas translúcidas (continuidad con los episodios ya publicados), pero cada personaje se reconoce solo por la silueta y por un accesorio, tiene manos, pies, cejas y gestos, y hay un amigo mudo que hace de «sidekick».

| Personaje | Silueta | Accesorio | Carácter |
|---|---|---|---|
| **Pompi** (protagonista) | Redondo, el más grande | Gorro de capitán de barquito de papel | Curioso y un poco testarudo; aprende en cada episodio |
| **Plum** | Alto, tipo huevo, más pequeño | Gafas redondas y lazo rosa | Tímida y cuidadosa; le gusta el orden |
| **Doti** | Ancho y achatado | Boina rosa y lunares de colores | Artista, ríe mucho |
| **Cuaki** (amigo) | Patito de goma | — | Solo dice «cuac»; mueve el pico y parpadea; está en todos los episodios |

## Cómo se mueven (3-5 años necesitan acción y variedad)
- **Gestos:** bailan, aplauden, saludan, señalan, levantan los brazos y se mecen (nanas). Cambian por sección.
- **Foco por sección:** cuando la letra nombra a un personaje, ese pasa al centro, más grande, y los otros lo miran y aplauden. En el estribillo bailan los tres.
- **Cejas y mirada:** alegre, sorpresa (puente) y curioso; los ojos siguen a quien protagoniza.
- **Objeto del tema:** cada sección enseña un objeto distinto (frutas, formas, tiempo, juguetes…) que aparece con un rebote. Lista en `escenario.objetos` del spec; objetos disponibles: manzana, naranja, pera, fresa, platano, uvas, circulo, cuadrado, triangulo, estrella, corazon, sol, nube, gota, luna, barco, pez, pelota, patito.
- **Escenarios** (`escenario.fondo`): `dia` (arcoíris), `sol` (sol que gira), `lluvia` (lluvia y arcoíris suave), `noche` (luna y estrellas; nanas).

## Mundo y reglas
Una bañera enorme con islas de jabón donde se apoyan los personajes, patitos de goma como barcas y un grifo-cascada. Paleta: turquesa, lila, amarillo pastel y blanco; fondos limpios.

Nunca hay peligro real; si algo sale mal se resuelve con calma, ayuda y una canción. Sin personajes humanos en pantalla. Sin texto en pantalla salvo la letra de la canción.

## Código
`video/escena.py` (`personaje`, `isla`, `patito` = Cuaki, `objeto`, `clima`, `fondo(var)`), `video/montar.py` (foco, gestos, objetos) y `video/perfil.py` (miniaturas, avatar, banner).

**Banner de vídeo (25/12/2026):** `video/banner_video.py <salida.mp4>` monta un bucle de 12 s con los cuatro cantando en la bañera, sin letras (YouTube pone encima el nombre del canal: en ordenador solo se ve la franja de arriba; en móvil, el centro). Se sube al canal como vídeo oculto y se elige en Studio → Personalización → Banner → Vídeo cuando YouTube ofrezca esa opción en el canal.
