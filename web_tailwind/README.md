# Web Tailwind CSS 4+

Módulo para integrar Tailwind CSS 4+ en Odoo 19.

## Descripción

Este módulo proporciona una integración completa de Tailwind CSS 4+ para Odoo 19, permitiendo usar todas las utilidades de Tailwind en cualquier módulo de Odoo de manera sencilla.

## Características

- ✅ Tailwind CSS 4+ totalmente integrado
- ✅ Configuración optimizada para Odoo
- ✅ Sistema de build automático
- ✅ Compatible con backend y frontend
- ✅ Preflight deshabilitado para no interferir con estilos de Odoo
- ✅ Configuración con `!important` para mayor especificidad

## Instalación

### 1. Requisitos previos

Asegúrate de tener Node.js y npm instalados:

```bash
node --version  # Debe ser v18 o superior
npm --version
```

### 2. Instalar dependencias

Navega al directorio del módulo e instala las dependencias de npm:

```bash
cd odoo_addons_custom/web_tailwind
npm install
```

### 3. Compilar Tailwind CSS

Genera el archivo CSS de salida:

```bash
# Build único
npm run build

# Build en modo watch (recompila automáticamente)
npm run watch

# Build para producción (minificado)
npm run build:prod
```

### 4. Instalar el módulo en Odoo

1. Reinicia el servidor de Odoo
2. Actualiza la lista de aplicaciones
3. Busca "Web Tailwind CSS 4+" e instálalo

## Uso

### En tu módulo personalizado

1. Agrega `web_tailwind` como dependencia en tu `__manifest__.py`:

```python
{
    'name': 'Mi Módulo',
    'depends': [
        'web',
        'web_tailwind',  # Agrega esta línea
    ],
    # ... resto de la configuración
}
```

2. Usa las clases de Tailwind en tus templates XML:

```xml
<template id="mi_template">
    <div class="flex items-center justify-between p-4 bg-blue-500 text-white">
        <h1 class="text-2xl font-bold">¡Hola Tailwind!</h1>
        <button class="px-4 py-2 bg-white text-blue-500 rounded hover:bg-gray-100">
            Clic aquí
        </button>
    </div>
</template>
```

### En vistas backend

```xml
<record id="view_form_mi_modelo" model="ir.ui.view">
    <field name="name">mi.modelo.form</field>
    <field name="model">mi.modelo</field>
    <field name="arch" type="xml">
        <form>
            <sheet>
                <div class="grid grid-cols-2 gap-4">
                    <div class="col-span-1">
                        <field name="name" class="text-lg font-semibold"/>
                    </div>
                    <div class="col-span-1">
                        <field name="date" class="text-gray-600"/>
                    </div>
                </div>
            </sheet>
        </form>
    </field>
</record>
```

### En controladores y QWeb

```xml
<template id="portal_mi_pagina" name="Mi Página">
    <t t-call="portal.portal_layout">
        <div class="container mx-auto px-4 py-8">
            <h1 class="text-4xl font-bold mb-6 text-gray-800">
                Mi Página Personalizada
            </h1>
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div class="bg-white shadow-lg rounded-lg p-6 hover:shadow-xl transition-shadow">
                    <h2 class="text-xl font-semibold mb-2">Card 1</h2>
                    <p class="text-gray-600">Contenido aquí...</p>
                </div>
                <!-- Más cards... -->
            </div>
        </div>
    </t>
</template>
```

## Configuración

### Personalizar Tailwind

Puedes personalizar la configuración de Tailwind editando el archivo [`tailwind.config.js`](tailwind.config.js):

```javascript
module.exports = {
  theme: {
    extend: {
      colors: {
        'odoo-primary': '#714B67',
        'odoo-secondary': '#8F7999',
      },
      fontFamily: {
        'odoo': ['Lato', 'sans-serif'],
      },
    },
  },
  plugins: [
    // Agrega plugins aquí si es necesario
  ],
}
```

### Agregar contenido personalizado

El archivo [`tailwind.config.js`](tailwind.config.js) está configurado para escanear:

- Archivos del módulo actual: `./static/src/**/*.{js,xml}`
- Archivos de vistas: `./views/**/*.xml`
- Archivos de otros módulos: `../**/static/src/**/*.{js,xml}` y `../**/views/**/*.xml`

Después de modificar la configuración, recompila con:

```bash
npm run build
```

## Desarrollo

### Modo watch

Para desarrollo activo, usa el modo watch que recompila automáticamente cuando detecta cambios:

```bash
cd odoo_addons_custom/web_tailwind
npm run watch
```

Deja este proceso corriendo mientras desarrollas y cualquier cambio en tus templates se reflejará automáticamente en el CSS compilado.

### Estructura del módulo

```
web_tailwind/
├── __init__.py
├── __manifest__.py
├── README.md
├── package.json
├── tailwind.config.js
├── static/
│   └── src/
│       └── css/
│           ├── tailwind.input.css   # Archivo de entrada
│           └── tailwind.output.css  # Archivo generado (no editar)
└── views/
    └── assets.xml
```

## Notas Importantes

1. **Preflight deshabilitado**: El reset de Tailwind (preflight) está deshabilitado para evitar conflictos con los estilos base de Odoo.

2. **Important habilitado**: La configuración usa `important: true` para asegurar que las clases de Tailwind tengan mayor especificidad que los estilos de Odoo.

3. **Recompilación necesaria**: Después de agregar nuevas clases de Tailwind en tus templates, debes recompilar el CSS:
   ```bash
   npm run build
   ```

4. **Producción**: Para producción, usa el build minificado:
   ```bash
   npm run build:prod
   ```

## Solución de Problemas

### Las clases de Tailwind no se aplican

1. Verifica que el módulo esté instalado en Odoo
2. Asegúrate de haber compilado el CSS: `npm run build`
3. Limpia la caché del navegador
4. Verifica que tu módulo tenga `web_tailwind` como dependencia

### El CSS no se actualiza

1. Usa el modo watch durante el desarrollo: `npm run watch`
2. O ejecuta manualmente: `npm run build`
3. Reinicia el servidor de Odoo si es necesario

### Clases no encontradas

Si usas clases personalizadas o dinámicas, asegúrate de que estén en archivos que Tailwind escanea según [`tailwind.config.js`](tailwind.config.js).

## Soporte

Para reportar problemas o sugerir mejoras, contacta al equipo de desarrollo de ADA.

## Licencia

LGPL-3.0

## Autor

**ADA**  
https://www.ada.cr