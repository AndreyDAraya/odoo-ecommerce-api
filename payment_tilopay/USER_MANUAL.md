# Manual de Usuario - Pasarela de Pago TiloPay para Odoo

Este documento detalla cómo configurar y utilizar el módulo de TiloPay en Odoo para procesar pagos de forma segura y eficiente.

---

## 1. Introducción

El módulo **Payment Provider: TiloPay** permite a tus clientes pagar sus pedidos de eCommerce y facturas utilizando tarjetas de crédito o débito a través de la infraestructura de TiloPay (Costa Rica). Incluye funciones avanzadas como reembolsos automáticos y sincronización manual de estados.

## 2. Configuración del Administrador

### 2.1 Instalación

1. Ve al menú de **Aplicaciones**.
2. Busca el módulo `payment_tilopay`.
3. Haz clic en **Activar/Instalar**.

### 2.2 Configuración de Credenciales

Para que el sistema se comunique con TiloPay, debes ingresar tus llaves de API:

1. Ve a **Sitio Web** (o Facturación) > **Configuración** > **Proveedores de Pago**.
2. Localiza **TiloPay** y haz clic en él.
3. En la pestaña **Credenciales**, completa los siguientes campos proporcionados por tu ejecutivo de TiloPay:
   - **API User**: Nombre de usuario de API.
   - **API Password**: Contraseña de API.
   - **API Key**: Llave de API única para el comercio.
4. En la parte superior, cambia el estado a **Prueba** (para testing) o **Habilitado** (para producción).

---

## 3. Experiencia del Cliente

Cuando el cliente llega al checkout de tu tienda:

1. Selecciona **TiloPay** como método de pago.
2. Al confirmar, aparecerá una pantalla de "Redirección Segura".
3. **Autocompletado**: Odoo enviará automáticamente el nombre, correo, teléfono (con prefijo +506) y dirección del cliente para que no tenga que escribirlos de nuevo en la pasarela.
4. El sistema abrirá TiloPay en una **nueva pestaña**. Si el navegador bloquea las ventanas emergentes, el usuario encontrará un botón azul de **"ABRIR PASARELA DE PAGO"** para continuar manualmente.

---

## 4. Operaciones Avanzadas (Backend)

### 4.1 Sincronización Manual de Pagos

Si un cliente paga exitosamente pero cierra la pestaña antes de regresar a Odoo, la orden podría quedar como "Pendiente".

- Identifica la **Transacción de Pago** en Odoo.
- Encontrarás un botón llamado **"Sync TiloPay Status"**.
- Al pulsarlo, Odoo consultará a TiloPay en tiempo real. Si el pago fue exitoso, la orden se confirmará automáticamente.

### 4.2 Reembolsos (Refunds)

Puedes devolver dinero al cliente sin salir de Odoo:

1. Abre la factura pagada o la transacción de pago.
2. Haz clic en el botón **Reembolsar**.
3. Selecciona el monto (total o parcial).
4. Odoo enviará la instrucción a TiloPay y el dinero se devolverá a la tarjeta del cliente automáticamente.

---

## 5. Solución de Problemas Comunes

### Errores en el Pago

El sistema muestra mensajes claros para ayudar al cliente:

- **Fondos Insuficientes**: Se recomienda al cliente revisar su saldo o usar otra tarjeta.
- **CVV Inválido**: Error en el código de seguridad al dorso.
- **Tarjeta Reportada**: Indica que la tarjeta ha sido reportada como perdida o robada.

### Monedas Soportadas

Asegúrate de que tu sitio web use **Colones (CRC)** o **Dólares (USD)**. El botón de TiloPay no aparecerá para otras monedas no soportadas por la pasarela.

### Wkhtmltopdf Error

Si ves un error sobre "PDF" al finalizar un pago exitoso, esto es una configuración del servidor de Odoo relacionada con la impresión de facturas y no afecta el cobro en TiloPay.
