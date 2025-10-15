# Configuración del KYC en Portal Web de Odoo 19

## Resumen de Cambios Implementados

### 1. Configuración del Menú Web (`views/menu_web.xml`)

Se modificó completamente el archivo para usar la estructura correcta de templates de Odoo 19:

#### Cambios Realizados:

- **Portal My Home Menu**: Agregado enlace "Verificación KYC" en la página `/my/home`
- **Breadcrumbs**: Configurado breadcrumbs para navegación en la página KYC
- **Account Menu**: Agregado enlace en el menú desplegable de cuenta del usuario

#### Templates Implementados:

1. `portal_my_home_menu_kyc` - Añade el card de KYC en `/my/home`
2. `portal_my_home_breadcrumb_kyc` - Configura breadcrumbs para navegación
3. `portal_my_account_menu_kyc` - Añade link en el menú de cuenta del header

### 2. Permisos de Seguridad

#### Archivo: `security/ir.model.access.csv`

Agregados permisos para usuarios portal:

- `access_kyc_kyc_portal`: Permite a usuarios portal leer, escribir y crear registros KYC
- `access_kyc_ubo_portal`: Permite gestión de beneficiarios finales (UBO)

#### Archivo: `security/kyc_security.xml`

Agregadas reglas de acceso:

- `kyc_kyc_portal_rule`: Usuarios portal solo ven sus propios registros
- `kyc_ubo_portal_rule`: Usuarios portal solo gestionan UBOs de sus propios KYC

### 3. Rutas Web Configuradas

Las siguientes rutas están disponibles en el controlador (`controllers/portal.py`):

| Ruta                           | Método | Descripción                            |
| ------------------------------ | ------ | -------------------------------------- |
| `/my/kyc`                      | GET    | Muestra el formulario o estado del KYC |
| `/my/kyc/submit`               | POST   | Envía la solicitud KYC para revisión   |
| `/my/kyc/save_semilla`         | POST   | Guarda aceptación de valores Semilla   |
| `/my/kyc/save_confidentiality` | POST   | Guarda aceptación de confidencialidad  |
| `/my/kyc/save_personal_data`   | POST   | Guarda datos personales                |
| `/my/kyc/save_investment_type` | POST   | Guarda tipo de inversión               |
| `/my/kyc/reset_to_draft`       | GET    | Reinicia KYC rechazado a borrador      |

## Verificación de la Instalación

### Pasos para Verificar:

1. **Actualizar el módulo**:

   ```bash
   # Desde la interfaz de Odoo
   Apps > ada_semilla_kyc > Actualizar

   # O desde CLI
   ./odoo-bin -u ada_semilla_kyc -d tu_base_de_datos
   ```

2. **Verificar permisos**:

   - Ir a: Configuración > Usuarios y Compañías > Usuarios
   - Seleccionar un usuario portal
   - Verificar que tenga acceso al grupo "Portal"

3. **Probar acceso al portal**:

   - Ingresar como usuario portal
   - Navegar a: `http://localhost:8069/my/home`
   - Verificar que aparezca el card "Verificación KYC"

4. **Probar el formulario KYC**:
   - Hacer clic en "Verificación KYC"
   - Verificar que se cargue el formulario en: `http://localhost:8069/my/kyc`
   - Completar los pasos del wizard
   - Enviar la solicitud

## Estructura de Navegación

```
Portal Web (Autenticado)
└── My Account (/my/home)
    ├── Quotations
    ├── Orders
    ├── Invoices
    └── Verificación KYC (/my/kyc) ← NUEVO
        ├── Paso 1: Valores Semilla
        ├── Paso 2: Confidencialidad
        ├── Paso 3: Datos Personales
        ├── Paso 4: Tipo de Inversión
        └── Paso 5: Documentos y Envío
```

## Estados del KYC

| Estado      | Descripción                    | Vista Mostrada                        |
| ----------- | ------------------------------ | ------------------------------------- |
| `draft`     | Borrador, usuario puede editar | Formulario completo con wizard        |
| `submitted` | Enviado para revisión          | Vista de estado "En revisión"         |
| `approved`  | Aprobado por administrador     | Vista de estado "Aprobado"            |
| `rejected`  | Rechazado con motivo           | Vista de estado con opción de reenvío |

## Características de Seguridad

### Restricciones Implementadas:

1. ✅ Usuarios portal solo ven sus propios registros KYC
2. ✅ No pueden ver registros de otros usuarios
3. ✅ No pueden eliminar registros (solo crear, leer y escribir)
4. ✅ Administradores ven todos los registros

### Validaciones del Formulario:

- Campos obligatorios según tipo de inversión
- Validación de formato de email
- Validación de longitud de teléfono
- Aceptaciones legales requeridas antes de envío
- Documentos obligatorios según tipo de inversión

## Pruebas Recomendadas

### Test 1: Acceso desde Portal

```
1. Crear usuario portal
2. Acceder a http://localhost:8069/my/home
3. Verificar visibilidad de "Verificación KYC"
4. Hacer clic y verificar acceso a /my/kyc
```

### Test 2: Completar Formulario Personal

```
1. Seleccionar tipo de inversión: Personal
2. Completar todos los pasos del wizard
3. Subir documentos requeridos
4. Enviar solicitud
5. Verificar estado cambia a "submitted"
```

### Test 3: Completar Formulario Empresarial

```
1. Seleccionar tipo de inversión: Empresa
2. Completar datos de empresa
3. Agregar al menos un UBO
4. Subir documentos corporativos
5. Enviar solicitud
```

### Test 4: Flujo de Rechazo

```
1. Admin: Rechazar una solicitud con motivo
2. Portal User: Ver motivo de rechazo
3. Portal User: Hacer clic en "Editar y Reenviar"
4. Verificar formulario vuelve a estado draft
5. Editar y reenviar
```

## Solución de Problemas

### Problema: No aparece el menú KYC

**Solución**:

- Verificar que el módulo esté actualizado
- Limpiar caché del navegador
- Verificar que el usuario tenga grupo "Portal"

### Problema: Error 403 Forbidden

**Solución**:

- Verificar permisos en ir.model.access.csv
- Verificar reglas de seguridad en kyc_security.xml
- Actualizar módulo con: `-u ada_semilla_kyc`

### Problema: No se pueden subir archivos

**Solución**:

- Verificar tamaño máximo de archivo en configuración Odoo
- Verificar permisos de escritura en filesystem
- Verificar que el formulario use `enctype="multipart/form-data"`

### Problema: JavaScript no funciona

**Solución**:

- Verificar que exista el archivo: `/ada_semilla_kyc/static/src/js/kyc_form.js`
- Limpiar caché del navegador
- Verificar consola del navegador para errores

## Archivos Modificados

1. ✅ `views/menu_web.xml` - Configuración del menú portal
2. ✅ `security/ir.model.access.csv` - Permisos de acceso
3. ✅ `security/kyc_security.xml` - Reglas de seguridad

## Archivos Existentes (No Modificados)

- `controllers/portal.py` - Rutas web y lógica
- `views/portal_templates.xml` - Templates del formulario
- `views/kyc_views.xml` - Vistas backend
- `models/kyc.py` - Modelo de datos
- `static/src/js/kyc_form.js` - JavaScript del wizard

## Próximos Pasos

1. **Reiniciar el servidor Odoo** (si es necesario)
2. **Actualizar el módulo** desde la interfaz o CLI
3. **Probar con usuario portal** el flujo completo
4. **Verificar emails** de notificación de cambios de estado
5. **Configurar permisos adicionales** si es necesario

## Notas Importantes

- La URL principal es: `http://localhost:8069/my/kyc`
- El menú aparece automáticamente para usuarios autenticados con acceso portal
- Los archivos se almacenan en base64 en la base de datos
- Los emails se envían automáticamente en cambios de estado
- El wizard usa JavaScript para navegación entre pasos

## Contacto

Para soporte o preguntas: Andrey Delgado Araya
Sitio web: https://www.semilla.cr
