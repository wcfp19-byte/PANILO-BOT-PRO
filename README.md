# PANILO BOT PRO 3.0 ULTRA - base de integracion
1. Sube los archivos de esta carpeta a un repositorio privado de GitHub.
2. En Render crea un Blueprint desde el repositorio. El disco persistente requiere un plan compatible de pago. No publiques credenciales en GitHub.
3. Configura META_TOKEN, META_PHONE_ID, META_APP_SECRET y META_VERIFY_TOKEN desde Meta Developers. Revisa META_API_VERSION (por defecto v23.0) con la version habilitada en Meta.
4. Abre la URL HTTPS e inicia sesion con usuario admin y ADMIN_PASSWORD de Render. Esto inicializa la base.
5. Configura el webhook de Meta con URL https://TU-SERVICIO/webhook y el token de verificacion. Suscribe messages. Prueba con el numero de prueba de Meta.
6. En Chats usa Actualizar chats para consultar mensajes nuevos. Estado Atendido desactiva bot para ese cliente; Bot lo reactiva. Solo se envian textos dentro de 24 horas. No hay envio masivo.

Documentacion: https://developers.facebook.com/docs/whatsapp/cloud-api/

Limitaciones: prototipo de servidor, no desplegado ni probado con Meta real. No incluye IA, APK nativa, notificaciones push, plantillas aprobadas, multimedia, roles ni cola durable de reintentos. SQLite y un solo proceso; requiere mejoras de concurrencia, auditoria y seguridad antes de produccion. No importar respaldos no confiables. El acceso HTTP Basic requiere HTTPS. No usar datos reales hasta validar el sistema. El HTML requiere el servidor.

## 3.1 ULTRA AI
- Render: agrega OPENAI_API_KEY, opcional OPENAI_MODEL y FIREBASE_SERVICE_ACCOUNT_JSON (JSON de cuenta de servicio). Nunca publiques estas claves. Activa IA en Configuracion. La IA usa catalogo y reglas, y puede enviar datos de conversaciones a OpenAI; informa a clientes y limita datos sensibles.
- Firebase: crea proyecto Android com.panilo.bot, descarga google-services.json, agrega su contenido al secreto GitHub GOOGLE_SERVICES_JSON. Habilita FCM y configura la cuenta de servicio en Render.
- GitHub Actions: Android APK > Run workflow > descarga artefacto. APK debug para pruebas, no distribucion final. Abre la app, escribe URL HTTPS del servidor y clave admin. Autoriza notificaciones. Reabre y conecta para actualizar token. La interfaz administrativa es WebView; la conexion y push usan Android nativo Java.
- No se ha compilado ni probado la APK ni las APIs externas. No incluye biometria. Las notificaciones no contienen mensajes privados. El webhook es sincrono y no garantiza reintentos de envios fallidos; para produccion requiere cola durable y pruebas de concurrencia. Usa un solo worker y disco persistente.

## 3.2 actualizacion parcial
Menu inferior, herramientas, nueve temas, exportacion CSV web y seguridad biometrica Android mediante BiometricPrompt. La alternativa es la credencial del dispositivo, no un PIN propio de seis digitos. Activar desde el boton nativo Seguridad. No se ha compilado ni probado en telefono; exportacion desde WebView no verificada. Se mantienen servidor y configuraciones anteriores. Las restantes mejoras propuestas no estan implementadas. Meta sigue requiriendo configuracion y pruebas reales.

## 3.5
Actualizar los archivos del servidor en GitHub y desplegar en Render antes de abrir la APK. La interfaz se carga desde Render; instalar solamente la APK no actualiza el HTML. Se desactiva cache de WebView, se actualiza el nombre del artefacto y se ajusta el bloqueo al pasar a segundo plano. Compilacion y biometria fisica pendientes de prueba.

### 3.5
Bloqueo nativo activo por defecto, al inicio y tras dos minutos de inactividad. Alternativa: credencial del dispositivo Android. Requiere seguridad configurada en Android. Compilar y probar en dispositivo.
