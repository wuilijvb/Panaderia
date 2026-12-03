# Imágenes del catálogo Miga

Fotografías ilustrativas generadas por IA con la herramienta integrada de imágenes,
3 de diciembre de 2026. No son fotografías de productos físicos del negocio.
Los archivos WebP se sirven localmente; no requieren conexión externa ni fuentes
remotas. La conversión PNG a WebP solo optimiza formato/tamaño, sin cambiar contenido.

## Prompt de portada

Use case: photorealistic-natural. Create a photorealistic editorial food photograph
for the hero of Miga, a Mexican artisan bakery website. Wide landscape composition
3:2. A beautiful real rustic bakery table with golden butter croissants, traditional
Mexican vanilla and chocolate conchas with authentic scored shell sugar topping,
crusty bolillo rolls and baguettes, on warm natural linen and baking parchment,
a few flour crumbs, subtly textured cream plaster background, late morning side
window light, rich golden crusts, natural imperfect handmade texture, earthy warm
palette, inviting but elegant. Food stylist photography, realistic edible food,
shallow depth of field. No people, no hands, no words, no text, no logos, no watermark.
Main bread cluster center-right and fully in frame, restrained composition, no
excessive props.

## Prompt común de producto

Use case: product-mockup. Asset: square product photograph for the Miga artisan
bakery POS catalog. Subject: [subject below]. Photorealistic premium bakery food
photography, 3/4 overhead camera view, isolated composition centered on a matte
warm pale beige stone surface with a subtle small folded natural linen corner,
soft window light from upper left, warm honey tones, very realistic edible crust
texture and crumbs, gentle grounding shadow, cohesive restrained editorial style.
Bread fills 70% of the square; full bread in frame with generous clean margins,
no plates, no packaging, no flowers, no people, no words, no branding, no watermark,
no illustration. This is a single individual product asset, not a collage.

| Archivo | Subject |
|---|---|
| vanilla-concha.webp | one traditional Mexican vanilla concha, round golden brioche with a thick ivory vanilla sugar shell scored in authentic curved shell segments |
| chocolate-concha.webp | one traditional Mexican chocolate concha, round golden brioche with deep cocoa brown sugar shell topping scored into authentic curved shell segments |
| croissant.webp | one authentic French butter croissant with golden flaky laminated layers and curved tapered ends |
| bolillo.webp | two traditional Mexican bolillo bread rolls, oval tapered ends with a single lengthwise score, golden crisp thin crust and light flour dusting |
| chocolate-donut.webp | one beautiful ring-shaped yeast donut with glossy dark chocolate icing, visible center hole, no sprinkles |
| cinnamon-roll.webp | one artisan cinnamon roll with a very visible cinnamon spiral, light delicate cream icing, golden baked edges |
| butter-cookie.webp | three small round golden butter shortbread cookies with scalloped edges, fine crumb texture, simple elegant presentation |
| baguette.webp | one slender artisan baguette, several diagonal scoring cuts, golden rustic crust, a small cut piece showing airy crumb |

La selección en app.js reconoce los nombres de estos panes. Para productos nuevos
sin coincidencia, se usa la selección de panes como imagen genérica, con texto
alternativo que indica que es ilustrativa. No se permite inyectar URLs desde la BD.
