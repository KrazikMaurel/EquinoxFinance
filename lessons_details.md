# YoCode — Lessons Audit & 30-Lesson Backlog (Non-Technical Edition)

**Last updated:** 2026-05-01 (v2.87 — top-5 launch wave shipped as drafts)
**Companion to:** `seed_lessons.py`, `templates/landing/index.html`, `PRD_YoCode.md`

> ## Current state of execution (2026-05-01)
> - ✅ **Lessons 16–20 (the top-5 launch wave from §4) shipped as drafts** in `seed_lessons.py` under `status='draft'`. They're visible to super-admins at `/administracion/lecciones/` for review and **invisible to paid users** until their status flips to `'published'`. The seed command now reads `lesson_data.get('status', 'published')` per-lesson.
> - ⏳ **Existing-lesson refreshes (1–10) deferred.** Each existing lesson is 600–1400 lines of HTML; rewriting all 10 in a single delivery would generate ~10 KB of diff that no reviewer can scan responsibly. The recommendations in §1.1 / §1.2 below remain accurate; the planned approach is to refresh **one lesson per release** (smallest unit of review). Recommended order: L3 (file-renaming example) → L9 (ethics panel) → L10 (capstone tracks) → L1 (model names) → L4 (cut theory) → L6 (dataset) → L7 (template helper) → L8 (Streamlit intro) → L2 (mac/Win paths) → L5 (prompt patterns).
> - 🚦 **Publishing workflow (recommended for super-admin reviewing drafts):** open `/administracion/lecciones/`, click **"Editar"** on a draft, change `status` from "Borrador" → "Publicado", save. The lesson appears immediately in the dashboard's "Herramientas reales" section (since `number > CERTIFICATE_LESSON_COUNT = 10`). No re-seed needed.
**Audience for the lessons themselves:** Spanish-speaking professionals, business owners, parents, and curious adults with **zero programming background**. The user opens ChatGPT / Claude / Gemini, describes what they want in plain Spanish, and the AI builds it for them. **YoCode does not teach engineering — it teaches users how to *direct* AI to build everyday tools.**
**Audience for this document:** the engineer (or Claude Code) who will turn each backlog item into a full lesson in `seed_lessons.py`. Every item below contains enough detail to be built into a 30–45-minute lesson without further design input.

---

## 1. Current curriculum (15 lessons, seeded via `seed_lessons.py`)

### 1.1 Fundamentos (1–5) — certificate-bearing
| # | Title | Verdict |
|---|---|---|
| 1 | Introducción a los Asistentes de IA | **Keep.** Refresh model names quarterly. |
| 2 | Configurar Entorno de Programación | **Keep.** Separate Mac and Windows install paths into clearer parallel tracks. |
| 3 | Tu Primer Script con IA | **Refresh the example.** Replace the CSV parser with "renombrar y ordenar los archivos de tu carpeta de Descargas" — feels more magical to a non-tech audience. |
| 4 | Entendiendo el Código | **Refresh.** Cut theory by 30%, add more "encuentra el error en este código que escribió la IA" exercises. |
| 5 | Depuración con IA | **Keep, expand prompt patterns.** Add a "Estoy obteniendo X error con Y traceback…" patterns sub-section. |

### 1.2 Proyectos Reales (6–10) — certificate-bearing
| # | Title | Verdict |
|---|---|---|
| 6 | Automatización de Excel | **Keep, refresh dataset** (replace the fictional sales report with a payroll/AR/AP example). |
| 7 | Reportes Automáticos / PDFs | **Keep, simplify** by introducing a pre-built `report_template.py` helper. |
| 8 | Dashboards Interactivos | **Keep**, add a 5-minute "qué es Streamlit y por qué" intro. |
| 9 | Web Scraping Ético | **Refresh ethics section** to a full panel with concrete don'ts. |
| 10 | Tu solución completa (Final) | **Refresh.** Offer 3 capstone tracks ("dashboard de operaciones", "bot de reportes para clientes", "agenda automática") so users pick instead of starting from blank. |

### 1.3 "Herramientas reales" (11–15) — extra, non-certificate-bearing
| # | Title | Verdict |
|---|---|---|
| 11 | Seguridad y Buenas Prácticas con IA | Keep in extra track; mark "recommended early." |
| 12 | Recetario Familiar en HTML | Keep as the warm-up of the extra track. |
| 13 | Invitaciones y Tarjetas Digitales | Keep. |
| 14 | Portafolio Profesional | Refresh to a 3-page mini-site (home + about + contact). |
| 15 | Catálogo con WhatsApp | Refresh links / screenshots quarterly. |

---

## 2. Strategic recommendation

The founder said: *"I like the Fundamentos lessons but I want to know what you think."*

**My read:**
1. **Fundamentos (1–5) is the strongest part of the curriculum.** Don't touch the structure, only refresh examples.
2. **Proyectos Reales (6–10) is well-sized for the certificate.** 10 is enough to feel like an accomplishment, not so much that students drop out.
3. **"Herramientas reales" should grow indefinitely** with simple, popular, real-life ideas. The certificate stays anchored at lesson 10 forever — that's the contract with the user.
4. **No new lesson should require advanced concepts** (no APIs from scratch, no databases, no cloud deploys, no embeddings, no agents). If a lesson can't be completed by a user who only knows how to chat with ChatGPT and run a Python file in VS Code, it doesn't belong in YoCode.

---

## 3. The 30-Lesson Backlog (Non-Technical Edition)

Each lesson follows the same template so Claude Code can build it from this document alone:

- **Title** — Spanish, action-oriented, names what the user will *have* at the end.
- **Pitch (1 line)** — what the user builds, in plain language.
- **Para quién es** — the persona.
- **Lo que vas a aprender** — 3–4 concrete skills, in non-technical language.
- **Herramientas** — what the user opens (ChatGPT / Claude / Gemini / VS Code / Excel / Word).
- **Resultado tangible** — the file or artifact the user walks away with.
- **Tiempo estimado** — realistic for a non-tech adult.

The 30 are organized in 6 thematic clusters of 5 lessons each. **Difficulty rises within each cluster** so users can pick a cluster and progress through it.

---

### 🏠 Cluster A — Vida diaria y familia (5)

#### A1. Lista del super inteligente
- **Pitch:** Le dices a la IA qué quieres cocinar esta semana, y te genera la lista del super organizada por pasillo del supermercado.
- **Para quién es:** padres y madres de familia, parejas que cocinan en casa.
- **Lo que vas a aprender:** describir un menú semanal a la IA, pedir que organice ingredientes por categoría, exportar la lista a tu celular en formato de notas.
- **Herramientas:** ChatGPT (web), notas del celular o WhatsApp.
- **Resultado tangible:** un mensaje de WhatsApp listo para enviarte a ti mismo con la lista del super agrupada por pasillo.
- **Tiempo:** 30 minutos.

#### A2. Recordatorios de medicamentos para abuelitos
- **Pitch:** Le pasas a la IA la receta del doctor en una foto y te genera una hoja imprimible con los horarios de cada medicamento, casillas para palomear cuando se toma cada dosis, y un calendario semanal.
- **Para quién es:** hijos y nietos que cuidan a un familiar mayor.
- **Lo que vas a aprender:** subir una imagen de receta a ChatGPT, pedir un horario claro y legible, generar un PDF imprimible en formato de calendario.
- **Herramientas:** ChatGPT con visión (subir imagen), Word o Google Docs.
- **Resultado tangible:** un PDF de una página con horarios y casillas para imprimir y poner en el refrigerador.
- **Tiempo:** 30 minutos.

#### A3. Plan de actividades para tus hijos en vacaciones
- **Pitch:** Le dices a la IA las edades de tus hijos, dónde vives y cuántos días tienes; te arma un plan de actividades día por día con presupuesto, materiales y opciones para días lluviosos.
- **Para quién es:** padres y madres de familia con hijos en edad escolar.
- **Lo que vas a aprender:** describir tu situación familiar a la IA con detalle suficiente, pedir alternativas (días lluviosos, presupuestos bajos), copiar el plan a Google Docs o Notion.
- **Herramientas:** ChatGPT, Google Docs.
- **Resultado tangible:** un documento de 1–2 páginas con un plan diario de actividades.
- **Tiempo:** 35 minutos.

#### A4. Diario personal con coach IA
- **Pitch:** Cada mañana te haces 5 preguntas, copias tus respuestas a ChatGPT, y te da una mini-reflexión + 3 acciones del día. Lo guardas en un Google Doc para tener tu historial.
- **Para quién es:** cualquier persona que quiera empezar el hábito del journaling sin sentir que está perdiendo el tiempo.
- **Lo que vas a aprender:** crear un prompt reutilizable que se pegue cada día, mantener un Google Doc histórico, ver tu evolución a lo largo de las semanas.
- **Herramientas:** ChatGPT, Google Docs.
- **Resultado tangible:** un prompt-template guardado + un Google Doc personal de journaling.
- **Tiempo:** 30 minutos.

#### A5. Divide la cuenta del super entre roomies o pareja
- **Pitch:** Subes la foto de un ticket del super a ChatGPT y te dice cuánto le toca pagar a cada quien según lo que pidió cada uno.
- **Para quién es:** roomies, parejas que dividen gastos, organizadores de fiestas.
- **Lo que vas a aprender:** subir una foto de ticket, indicar quién pidió qué, exportar el resultado a un mensaje de WhatsApp listo para enviar.
- **Herramientas:** ChatGPT con visión, WhatsApp.
- **Resultado tangible:** un mensaje de WhatsApp con el desglose por persona y los totales.
- **Tiempo:** 25 minutos.

---

### 💼 Cluster B — Trabajo y oficina (5)

#### B1. Resumen de juntas en 60 segundos
- **Pitch:** Pegas la transcripción (o las notas que tomaste) de una junta y la IA te genera el resumen ejecutivo + lista de acciones con responsables y fechas.
- **Para quién es:** cualquier persona que vaya a juntas largas.
- **Lo que vas a aprender:** estructurar un prompt para que la IA te entregue siempre el mismo formato, separar acciones por responsable, exportar a un correo listo para enviar al equipo.
- **Herramientas:** ChatGPT, correo (Gmail / Outlook).
- **Resultado tangible:** un correo profesional con resumen + acciones, listo para mandar al equipo.
- **Tiempo:** 30 minutos.

#### B2. Cotización profesional en PDF en 5 minutos
- **Pitch:** Le dices a la IA qué le vas a cotizar al cliente, te arma un PDF profesional con tu logo, conceptos, precios, condiciones y vigencia.
- **Para quién es:** freelancers, consultores, dueños de pequeños negocios, contratistas.
- **Lo que vas a aprender:** describir tu servicio para que la IA arme la cotización, ajustar el formato a tu marca, generar un PDF con un script de Python que te dará la IA.
- **Herramientas:** ChatGPT, Python (VS Code), tu logo en PNG.
- **Resultado tangible:** un PDF de cotización profesional + el script para generar la próxima en 30 segundos.
- **Tiempo:** 40 minutos.

#### B3. Tu CV en 7 versiones para 7 vacantes
- **Pitch:** Pegas tu CV actual y la descripción del puesto que te interesa; la IA te entrega un CV ajustado a esa vacante, resaltando exactamente la experiencia que ese reclutador quiere ver.
- **Para quién es:** profesionistas en búsqueda activa, estudiantes haciendo sus primeras solicitudes.
- **Lo que vas a aprender:** preparar tu CV "maestro", pegar una descripción de puesto y pedir un ajuste personalizado, exportar a Word/PDF, mantener un archivo organizado de tus versiones.
- **Herramientas:** ChatGPT, Word o Google Docs.
- **Resultado tangible:** una carpeta con tu CV maestro + 3 versiones ya tailoreadas para vacantes reales.
- **Tiempo:** 45 minutos.

#### B4. Carta de presentación que sí te conteste el reclutador
- **Pitch:** Le pasas a la IA tu CV + la descripción de la vacante + 2 frases sobre por qué te interesa, y te entrega una carta de 1 página personalizada (no genérica).
- **Para quién es:** mismo persona que B3 — aplicantes profesionales o juniors.
- **Lo que vas a aprender:** estructurar un prompt con tres entradas (CV, vacante, motivación), revisar y editar el resultado para que suene tuyo, exportar a PDF.
- **Herramientas:** ChatGPT, Word o Google Docs.
- **Resultado tangible:** una carta de presentación pulida + un prompt reutilizable.
- **Tiempo:** 30 minutos.

#### B5. Bandeja cero: clasifica tu correo en 30 minutos
- **Pitch:** Copias el remitente y asunto de tus 50 correos sin leer; la IA te dice cuáles archivar, cuáles responder, y cuáles necesitan tu atención hoy.
- **Para quién es:** cualquier persona ahogada en su inbox.
- **Lo que vas a aprender:** preparar el listado de correos en formato simple para pegar a la IA, definir tus propias reglas de clasificación, ejecutar el plan.
- **Herramientas:** ChatGPT, tu cliente de correo (Gmail / Outlook).
- **Resultado tangible:** un inbox vacío al final de la sesión y una rutina semanal de 15 minutos.
- **Tiempo:** 35 minutos.

---

### 🎂 Cluster C — Eventos y celebraciones (5)

#### C1. Invitación digital de cumpleaños o boda
- **Pitch:** Le dices a la IA los datos del evento (fecha, lugar, dress code) y te entrega una invitación HTML linda que puedes mandar por WhatsApp como link.
- **Para quién es:** cualquiera que organice una fiesta.
- **Lo que vas a aprender:** describir un evento con detalle (estilo, paleta de colores, ambiente), pedir el HTML a la IA, abrirlo en el navegador y compartirlo.
- **Herramientas:** ChatGPT, VS Code (solo para guardar el archivo), tu navegador.
- **Resultado tangible:** un archivo `invitacion.html` bonito, listo para subir a la nube y compartir el link por WhatsApp.
- **Tiempo:** 35 minutos.

#### C2. Lista de regalos navideños con ideas y presupuesto
- **Pitch:** Le pasas a la IA la lista de tus 12 familiares, sus edades, gustos y tu presupuesto total; te entrega una hoja con sugerencias de regalo + total estimado.
- **Para quién es:** familias grandes, intercambios de la oficina.
- **Lo que vas a aprender:** describir personalidades en pocas palabras útiles, pedir ideas con rango de precio, exportar la lista a Excel o Google Sheets.
- **Herramientas:** ChatGPT, Google Sheets o Excel.
- **Resultado tangible:** una hoja de cálculo con regalos + presupuesto + estado (comprado / pendiente).
- **Tiempo:** 30 minutos.

#### C3. Plan de boda o XV años con presupuesto
- **Pitch:** Le dices a la IA cuántos invitados, cuándo y cuánto tienes; te arma un plan completo (catering, salón, fotógrafo, decoración) con rango de precios reales en tu ciudad.
- **Para quién es:** novios, papás de quinceañera, organizadores de eventos personales.
- **Lo que vas a aprender:** estructurar un brief de evento, pedir alternativas en distintos rangos de precio, generar un Excel con presupuesto detallado.
- **Herramientas:** ChatGPT, Excel o Google Sheets.
- **Resultado tangible:** un presupuesto completo en Excel + checklist de preparativos por mes.
- **Tiempo:** 45 minutos.

#### C4. Tarjetas de agradecimiento personalizadas para 50 invitados
- **Pitch:** Le das a la IA la lista de invitados con su regalo, y te entrega 50 mensajes de agradecimiento personalizados (no copy-paste) listos para imprimir o mandar por WhatsApp.
- **Para quién es:** novios después de la boda, padres después de los XV.
- **Lo que vas a aprender:** preparar la lista en formato CSV simple, pedir mensajes personalizados con un mismo tono, exportar a un solo documento o a 50 mensajes individuales.
- **Herramientas:** ChatGPT, Word o WhatsApp.
- **Resultado tangible:** 50 mensajes personalizados listos para enviar.
- **Tiempo:** 35 minutos.

#### C5. Plan de viaje familiar de 7 días
- **Pitch:** Le dices a la IA el destino, número de personas, edades y presupuesto; te arma el itinerario día por día con horarios, lugares para comer y costos estimados.
- **Para quién es:** familias planeando vacaciones.
- **Lo que vas a aprender:** describir tu viaje con detalle (preferencias, alergias, intereses por edad), pedir alternativas para días de mal clima, exportar a un PDF imprimible.
- **Herramientas:** ChatGPT, Google Docs.
- **Resultado tangible:** un itinerario de viaje día por día + presupuesto estimado.
- **Tiempo:** 40 minutos.

---

### 🛒 Cluster D — Pequeños negocios y emprendimiento (5)

#### D1. Catálogo de productos para WhatsApp
- **Pitch:** Le subes a la IA fotos y precios de tus productos; te genera una página linda con los productos y un botón "Pedir por WhatsApp" que abre directo en el chat con el mensaje del producto pre-escrito.
- **Para quién es:** vendedores de Marketplace, panaderías, papelerías, tiendas de cosméticos.
- **Lo que vas a aprender:** organizar tus productos en una hoja simple, pedirle a la IA que arme el HTML, subirlo gratis (GitHub Pages, Netlify Drop), compartir el link.
- **Herramientas:** ChatGPT, una carpeta con tus fotos, una cuenta gratis de Netlify Drop.
- **Resultado tangible:** un link público que mandas por WhatsApp y tus clientes ven tu catálogo + piden con un click.
- **Tiempo:** 45 minutos.

#### D2. Recordatorios automáticos de pago para tus clientes
- **Pitch:** Mantienes un Excel con clientes y vencimientos; la IA te genera el correo de recordatorio personalizado para cada uno, agrupados por urgencia (vence hoy, vence esta semana, ya vencido).
- **Para quién es:** freelancers, consultores, despachos contables.
- **Lo que vas a aprender:** estructurar tu Excel de cuentas por cobrar, pedir correos con tono profesional pero firme, agrupar por urgencia.
- **Herramientas:** ChatGPT, Excel, tu correo.
- **Resultado tangible:** correos listos para enviar el lunes por la mañana, sin tener que escribir desde cero.
- **Tiempo:** 35 minutos.

#### D3. Generador de publicaciones para redes sociales (30 en 30 minutos)
- **Pitch:** Le dices a la IA de qué se trata tu negocio y le pides 30 publicaciones para Instagram (texto + sugerencia de imagen) listas para programar todo el mes.
- **Para quién es:** dueños de negocios pequeños, freelancers, creadores de contenido.
- **Lo que vas a aprender:** describir tu marca y voz, pedir variedad (educativo / promocional / detrás-de-cámaras), organizar las 30 en un calendario semanal.
- **Herramientas:** ChatGPT, Google Sheets para el calendario.
- **Resultado tangible:** un calendario de contenido de 30 días en Google Sheets.
- **Tiempo:** 40 minutos.

#### D4. Encuesta de satisfacción para tus clientes
- **Pitch:** Le dices a la IA qué quieres saber de tus clientes; te diseña una encuesta de 5 preguntas + un Google Form listo para mandar + el script que analiza las respuestas cuando lleguen.
- **Para quién es:** dueños de restaurantes, salones, gimnasios, comercios pequeños.
- **Lo que vas a aprender:** plantear las preguntas correctas, configurar Google Forms, pedir un análisis de las respuestas a la IA cuando lleguen.
- **Herramientas:** ChatGPT, Google Forms.
- **Resultado tangible:** una encuesta lista para mandar + plantilla de análisis de respuestas.
- **Tiempo:** 35 minutos.

#### D5. Promociones de temporada con descuentos calculados
- **Pitch:** Le pasas a la IA tus márgenes y te calcula descuentos válidos para la temporada (Buen Fin, Navidad, Día de las Madres) sin perder dinero.
- **Para quién es:** dueños de tiendas físicas o en línea.
- **Lo que vas a aprender:** explicarle a la IA tu estructura de costos, pedir descuentos que protejan tu margen, generar materiales gráficos de promoción con Canva + ChatGPT.
- **Herramientas:** ChatGPT, Excel, Canva (cuenta gratis).
- **Resultado tangible:** una hoja con 3 promociones de temporada + tu margen real con cada una.
- **Tiempo:** 40 minutos.

---

### 📊 Cluster E — Datos personales y finanzas (5)

#### E1. Control de gastos familiar
- **Pitch:** Pegas en un Excel tus movimientos del banco; la IA los categoriza (super, gasolina, restaurantes, servicios) y te genera un reporte mensual con las 3 categorías donde más gastas.
- **Para quién es:** cualquier persona o familia que quiera entender en qué se va el dinero.
- **Lo que vas a aprender:** descargar el estado de cuenta del banco en CSV, pedirle a la IA que categorice, generar gráficas simples en Excel.
- **Herramientas:** ChatGPT, tu banca en línea, Excel o Google Sheets.
- **Resultado tangible:** un reporte mensual con categorías + gráfica de pastel.
- **Tiempo:** 40 minutos.

#### E2. Ahorrador con metas: cuánto guardar para tu meta
- **Pitch:** Le dices a la IA cuánto cuesta tu meta (un viaje, una laptop, una boda) y para cuándo la quieres; te calcula cuánto ahorrar por mes y por semana, y te entrega una hoja para palomear cada quincena.
- **Para quién es:** cualquier persona con una meta de ahorro.
- **Lo que vas a aprender:** plantear bien tu meta, calcular escenarios (¿y si me retraso un mes?), imprimir un tracker.
- **Herramientas:** ChatGPT, Excel o Google Sheets.
- **Resultado tangible:** un tracker imprimible de ahorro semanal.
- **Tiempo:** 25 minutos.

#### E3. Planificador de pagos del mes
- **Pitch:** Le pasas a la IA tu fecha de pago + tus gastos fijos + tu meta de ahorro; te entrega un calendario donde pagar qué día para que nunca te falte para el supermercado.
- **Para quién es:** trabajadores asalariados que viven al día.
- **Lo que vas a aprender:** estructurar tus ingresos y gastos fijos, planear los días de pago, mantener un colchón mínimo en la cuenta.
- **Herramientas:** ChatGPT, Excel o Google Sheets.
- **Resultado tangible:** un calendario de pagos del mes + alerta los días claves.
- **Tiempo:** 35 minutos.

#### E4. Lista de reclamos bancarios automáticos
- **Pitch:** ¿Te cobraron de más en tu tarjeta? Le explicas a la IA en lenguaje natural qué pasó, te genera la carta formal de reclamo lista para mandar al banco.
- **Para quién es:** cualquier persona que necesite reclamar un cargo, una entrega que no llegó, un servicio mal prestado.
- **Lo que vas a aprender:** describir un problema con detalle suficiente, pedir una carta con tono firme pero correcto, exportar como PDF.
- **Herramientas:** ChatGPT, Word o Google Docs.
- **Resultado tangible:** una carta de reclamo en PDF lista para mandar.
- **Tiempo:** 25 minutos.

#### E5. Comparador de servicios: internet, celular, seguro
- **Pitch:** Le pegas a la IA las 3 opciones que estás considerando (con sus letras chiquitas) y te entrega un comparativo claro con cuál te conviene según lo que más usas.
- **Para quién es:** cualquier persona contratando un servicio.
- **Lo que vas a aprender:** copiar fichas técnicas y pegarlas a la IA, pedir un comparativo en tabla, identificar las trampas en letras chiquitas.
- **Herramientas:** ChatGPT, las páginas web de los proveedores.
- **Resultado tangible:** una tabla comparativa con la recomendación final.
- **Tiempo:** 30 minutos.

---

### ✍️ Cluster F — Texto, contenido y aprendizaje (5)

#### F1. Reescribe tu correo: del enojado al profesional
- **Pitch:** Escribes el correo como te sale del corazón (incluso enojado) y la IA lo reescribe profesional sin perder tu punto.
- **Para quién es:** cualquier persona que tenga que mandar correos difíciles a clientes, jefes, proveedores.
- **Lo que vas a aprender:** escribir el "borrador honesto", pedir distintos tonos (firme, conciliador, urgente), revisar antes de enviar.
- **Herramientas:** ChatGPT, tu correo.
- **Resultado tangible:** un correo profesional listo para enviar sin remordimientos.
- **Tiempo:** 20 minutos.

#### F2. Estudia para tu examen con la IA como tutor
- **Pitch:** Le pegas a la IA tus apuntes o el PDF del libro; te genera un resumen, tarjetas de memorización (flashcards) y un examen de práctica con sus respuestas.
- **Para quién es:** estudiantes de prepa, universidad y profesionistas certificándose.
- **Lo que vas a aprender:** subir un PDF a ChatGPT, pedir resúmenes en distintos formatos, hacer que la IA te tome el examen y te explique los errores.
- **Herramientas:** ChatGPT, tus apuntes en PDF o Word.
- **Resultado tangible:** un kit de estudio (resumen + flashcards + examen) en una sola sesión.
- **Tiempo:** 40 minutos.

#### F3. Transcribe y resume cualquier video de YouTube
- **Pitch:** Pegas el link de un video largo (un curso, una conferencia, un capítulo de podcast); la IA te entrega el resumen escrito y los 5 puntos más importantes.
- **Para quién es:** cualquier persona que quiera consumir más contenido en menos tiempo.
- **Lo que vas a aprender:** copiar la transcripción que YouTube ya genera automáticamente, pegarla a la IA, pedir resúmenes en formatos útiles (resumen ejecutivo, lista de acciones, mind-map).
- **Herramientas:** ChatGPT, YouTube (función de transcripción).
- **Resultado tangible:** un resumen escrito de un video largo, en 5 minutos en lugar de 1 hora.
- **Tiempo:** 25 minutos.

#### F4. Tu portafolio profesional en una sola página
- **Pitch:** Le dices a la IA qué haces y para quién; te entrega una página web personal con tu nombre, tres proyectos destacados, tu contacto y un CV descargable.
- **Para quién es:** freelancers, profesionistas en transición de carrera, recién egresados.
- **Lo que vas a aprender:** describir tu posicionamiento profesional con claridad, pedir el HTML, publicarlo gratis con tu nombre como dominio.
- **Herramientas:** ChatGPT, VS Code, Netlify Drop o GitHub Pages.
- **Resultado tangible:** un sitio público en internet con tu portafolio.
- **Tiempo:** 50 minutos.

#### F5. Genera capítulos de un cuento para tus hijos
- **Pitch:** Le dices a la IA los nombres de tus hijos y un escenario que les guste (dinosaurios, princesas, espacio); te entrega capítulos cortos para leerles antes de dormir, con ellos como protagonistas.
- **Para quién es:** padres y madres con niños chicos.
- **Lo que vas a aprender:** mantener la continuidad entre capítulos, pedir distintos finales (educativos, divertidos, suspenso), formatear como librito imprimible.
- **Herramientas:** ChatGPT, Word o Google Docs.
- **Resultado tangible:** un mini-libro de 7 capítulos con tus hijos como personajes principales.
- **Tiempo:** 40 minutos.

---

## 4. Priorities — what to build first

If picking just 5 to launch the new "Herramientas reales" track:

1. **A1 — Lista del super inteligente** (universal pain, 30 minutes, instant magic). ✅ **Shipped as Lesson 16 (draft)** in v2.87.
2. **B1 — Resumen de juntas en 60 segundos** (highest career-leverage; resonates with the office worker testimonials on `/`). ✅ **Shipped as Lesson 17 (draft)** in v2.87.
3. **C1 — Invitación digital de cumpleaños o boda** (high emotional resonance, easy to share, viral potential). ✅ **Shipped as Lesson 18 (draft)** in v2.87.
4. **D1 — Catálogo de productos para WhatsApp** (already proven by the panadería testimonial on `/`; refresh / formalize the lesson). ✅ **Shipped as Lesson 19 (draft)** in v2.87.
5. **F1 — Reescribe tu correo** (the simplest possible "AI as a writing assistant" — many users will use this every week). ✅ **Shipped as Lesson 20 (draft)** in v2.87.

This launch wave hits 5 distinct audience segments — family, office worker, event organizer, small-business owner, professional communicator — with no overlap.

> **Status:** all 5 lessons are seeded as drafts as of 2026-05-01. Super-admin reviews them at `/administracion/lecciones/`, edits the title/copy if needed, and flips `status` to "Publicado" to release them on the public dashboard.

---

## 5. Implementation notes

- **Adding a new lesson:** add a dict to `seed_lessons.py` with `number` ≥ 16 and `lesson_type='practical'`, then run `python manage.py seed_lessons` (idempotent via `update_or_create(number=...)`). The dashboard's "Herramientas reales" section auto-renders any lesson with `number > CERTIFICATE_LESSON_COUNT` (currently 10) per `apps/content/views.py`.
- **Sequential locking:** the dashboard locks lesson N until lesson N-1 is completed. For the extras track, the "extras" lessons should each have their own prerequisite chain (e.g., #16 unlocks #17, etc.) to keep the structure simple. If a lesson can be completed independently, set its prerequisite to lesson 10 so it unlocks immediately after the certificate is earned.
- **Certificate immutability:** `CERTIFICATE_LESSON_COUNT = 10` is a module-level constant in `apps/content/views.py`. **Do not increase it.** New lessons (16, 17, …, 45) must never gate the certificate.
- **Stroke-width compliance:** all new lesson HTML must use `stroke-width="1.5"` per `design_rules.md` §29.2 (no `stroke-width="2"` outside the v2.81 audit batch). Use `icon-glass` (§13.5) on saturated gradient icon containers.
- **Lesson HTML scope:** keep lessons short. The user opens VS Code, follows ~5 short blocks of HTML/Python, and walks away with a working artifact. If a lesson exceeds ~30 minutes of reading + ~30 minutes of doing, split it.
- **Tone:** Spanish (México), informal `tú`, no jargon. The reader has never heard of "API", "JSON", "regex", "embeddings", "agents", "RAG", or "MCP". If a concept is necessary, define it in 1 sentence the first time and never assume it's known.
- **No new technical dependencies:** the user's machine has Python + VS Code + a browser + ChatGPT. New lessons must work with that stack. Acceptable additions: `openpyxl` (Excel), `reportlab` (PDF), `requests` (web), Streamlit (dashboards) — anything else should be flagged in the lesson plan for review.
