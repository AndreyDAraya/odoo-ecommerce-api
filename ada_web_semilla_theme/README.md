# Semilla Web Theme for Odoo CE V19

Tema web sostenible y moderno diseñado específicamente para Semilla - la plataforma de intercambio descentralizado y ecosistema de tokens sostenibles de Costa Rica.

## Descripción

Semilla Web Theme es un tema empresarial sostenible diseñado específicamente para el ecosistema de tokens Semilla y la plataforma DEX (intercambio descentralizado). Este tema refleja el enfoque en sostenibilidad ambiental, finanzas descentralizadas (DeFi) y tecnología blockchain con una estética natural y moderna.

## Características Principales

### 🎨 **Diseño Tecnológico Sofisticado**
- **Paleta de colores verde y azul**: Colores tecnológicos profesionales que transmiten innovación
- **Tipografía moderna**: Inter, JetBrains Mono, y Space Grotesk para un look tecnológico
- **Efectos visuales avanzados**: Animaciones CSS3, efectos de partículas, y transiciones suaves
- **Diseño responsivo**: Optimizado para todos los dispositivos y pantallas

### ✨ **Efectos Interactivos Avanzados**
- **Animaciones de scroll**: Elementos que aparecen al hacer scroll con IntersectionObserver
- **Efectos magnéticos**: Botones con efectos magnéticos y ripple al hacer clic
- **Partículas tecnológicas**: Efectos de partículas flotantes en las secciones hero
- **Efectos de typewriter**: Animación de escritura automática para títulos
- **Parallax suave**: Efectos de parallax sutiles para profundidad

### 🚀 **Funcionalidades Empresariales**
- **Contadores animados**: Estadísticas que se animan cuando entran en vista
- **Progress bar de scroll**: Barra de progreso que muestra el avance de lectura
- **Back to top inteligente**: Botón que aparece/desaparece según el scroll
- **Navigation sticky**: Navegación que se adapta al scroll con efectos de blur
- **Lazy loading**: Carga optimizada de imágenes para mejor rendimiento

### 📱 **Optimización Móvil**
- **Touch-friendly**: Optimizado para interacciones táctiles
- **Menú móvil overlay**: Menú móvil con efectos de backdrop y blur
- **Responsive breakpoints**: Adaptación perfecta a todos los tamaños de pantalla
- **Performance móvil**: Assets optimizados para conexiones móviles

### 🛠 **Website Builder Integration**
- **Snippets personalizados**: Bloques de contenido específicos para Ada Innovation Labs
- **Opciones de personalización**: Configuraciones fáciles desde el Website Builder
- **Templates especializados**: Plantillas para servicios tecnológicos
- **Compatibilidad completa**: 100% compatible con Odoo Website Builder

## Identidad de Ada Innovation Labs

### Información de la Empresa
- **Nombre**: Ada Innovation Labs
- **Ubicación**: San José, Costa Rica
- **Tipo**: Laboratorio de Innovación Tecnológica
- **Incubadora**: Momentum Incubadora de Impacto S.R.L. (45% participación)
- **Misión**: Crear el primer laboratorio de innovación que se sustenta con su propia inversión para dedicarse a innovar en tecnología a favor del bienestar de los costarricenses

### Servicios Empresariales Especializados
1. **ERP Odoo 18 Multi-tenant**: Instancias completamente segregadas por cliente con módulos especializados por sector
2. **Infraestructura IaaS Avanzada**: Servidores Linux dedicados, contenedores Docker, proxy reverso, SSL/TLS end-to-end, monitoreo 24/7
3. **Email Corporativo Completo**: Stack integrado - Postfix (SMTP), Dovecot (IMAP/POP3), Roundcube personalizado, PostfixAdmin, Rspamd anti-spam/malware
4. **Nextcloud Enterprise**: Colaboración con almacenamiento segregado por cliente, sincronización multiplataforma, carpetas grupales organizadas
5. **Apps Móviles Empresariales**: Aplicaciones nativas iOS/Android con integración directa a Odoo, interfaces brandizadas por cliente
6. **SSO y Seguridad Empresarial**: Single Sign-On con Authelia, gestión unificada de usuarios, MFA, políticas de seguridad personalizables

### Modelo de Negocio Multi-tenant
- **Arquitectura Segregada**: Cada cliente obtiene su propia instancia Odoo completamente separada
- **Email Personalizado**: Dominios de email corporativo con configuración dedicada por cliente
- **Almacenamiento Aislado**: Carpetas Nextcloud completamente segregadas por cliente
- **Branding Corporativo**: Apps móviles e interfaces con marca propia del cliente
- **Escalabilidad Automática**: Crecimiento sin interrupciones de servicio

### Stack Tecnológico Empresarial
**Frontend:**
- Aplicaciones web responsivas
- Apps móviles nativas (iOS/Android)
- Interfaces Roundcube personalizadas por cliente

**Backend:**
- Odoo 18 (ERP Multi-tenant)
- Postfix/Dovecot (Email Enterprise Stack)
- Nextcloud (Files & Collaboration)
- Authelia (SSO & Authentication)

**Infraestructura:**
- Servidores Linux dedicados
- Contenedores Docker con orchestración
- Proxy reverso con SSL/TLS encryption
- Monitoreo 24/7 y backup automático
- Arquitectura escalable y resiliente

### Mercado Objetivo
1. **PYMES Costarricenses** - Empresas en proceso de digitalización
2. **Empresas en Crecimiento** - Necesidades de escalabilidad de sistemas
3. **Startups Tecnológicas** - Infraestructura rápida de despliegue
4. **Empresas Tradicionales** - Transformación digital integral

## Instalación

### Prerrequisitos
- Odoo CE V19 instalado y funcionando
- Módulo Website activado
- Permisos de administrador

### Pasos de Instalación

1. **Copiar el módulo**
   ```bash
   cp -r ada_web_theme /path/to/odoo/addons/
   ```

2. **Actualizar lista de apps**
   - Ir a `Apps` en Odoo
   - Actualizar la lista de aplicaciones
   - Buscar "Ada Innovation Labs Web Theme"

3. **Instalar el tema**
   - Hacer clic en `Install`
   - Esperar a que complete la instalación

4. **Activar el tema**
   - Ir a `Website` → `Configuration` → `Settings`
   - En la sección "Website Theme", seleccionar "Ada Innovation Labs Web Theme"
   - Guardar cambios

## Estructura del Módulo

```
ada_web_theme/
├── __init__.py                 # Inicialización del módulo
├── __manifest__.py             # Configuración del módulo
├── README.md                   # Esta documentación
├── static/
│   ├── description/
│   │   └── icon.png           # Icono del módulo
│   └── src/
│       ├── css/
│       │   └── ada_web_theme.css  # Estilos principales
│       └── js/
│           └── ada_web_theme.js   # JavaScript interactivo
└── views/
    ├── layout.xml             # Layout principal
    ├── header.xml             # Header personalizado
    ├── footer.xml             # Footer empresarial
    ├── homepage.xml           # Página de inicio
    └── snippets.xml           # Snippets personalizados
```

## Paleta de Colores

### Colores Principales
- **Ada Primary Green**: `#00d4aa` - Verde tecnológico principal
- **Ada Primary Blue**: `#00b4d8` - Azul tecnológico principal
- **Ada Secondary Blue**: `#0077b6` - Azul secundario
- **Ada Deep Blue**: `#023e8a` - Azul profundo
- **Ada Tech Green**: `#22c55e` - Verde tecnológico
- **Ada Innovation Green**: `#10b981` - Verde innovación

### Gradientes Tecnológicos
- **Primary Gradient**: `linear-gradient(135deg, #00d4aa 0%, #00b4d8 100%)`
- **Secondary Gradient**: `linear-gradient(135deg, #0077b6 0%, #023e8a 100%)`
- **Tech Gradient**: `linear-gradient(135deg, #22c55e 0%, #0ea5e9 100%)`
- **Innovation Gradient**: `linear-gradient(135deg, #10b981 0%, #3b82f6 100%)`

### Colores Neutros
- **Ada Dark**: `#0f172a` - Fondo oscuro principal
- **Ada Slate**: `#1e293b` - Gris pizarra
- **Ada Gray**: `#334155` - Gris medio
- **Ada Light Gray**: `#64748b` - Gris claro

## Tipografía

### Fuentes Principales
- **Inter**: Fuente principal para texto y UI (300-800 weights)
- **JetBrains Mono**: Fuente monoespaciada para código y tech elements
- **Space Grotesk**: Fuente display para títulos y headers

### Sistema Tipográfico
```css
--ada-font-primary: 'Inter', sans-serif;      /* Texto general */
--ada-font-mono: 'JetBrains Mono', monospace; /* Elementos tech */
--ada-font-display: 'Space Grotesk', sans-serif; /* Títulos */
```

## Componentes Personalizados

### Botones
- **btn-ada-primary**: Botón principal con gradiente verde-azul
- **btn-ada-secondary**: Botón secundario con borde y efectos hover
- **ada-pulse**: Clase para efecto de pulso en CTAs importantes

### Cards
- **ada-tech-card**: Tarjetas con efectos de hover y backdrop blur
- **ada-stat-item**: Elementos para mostrar estadísticas animadas
- **client-feature**: Elementos para características del modelo multi-tenant

### Animaciones
- **ada-fade-in**: Fade in al hacer scroll
- **ada-scale-hover**: Escala suave al hover
- **ada-typewriter**: Efecto de escritura automática
- **ada-floating**: Elementos flotantes sutiles

## Snippets Disponibles

### Secciones Empresariales
1. **Ada Hero Enterprise**: Sección hero con enfoque en arquitectura multi-tenant
2. **Ada Services Grid**: Grid de servicios empresariales especializados
3. **Ada Tech Stack**: Stack tecnológico empresarial completo
4. **Ada Stats Counter**: Métricas del laboratorio (45% Momentum, 6 servicios, meta 50 clientes 2025)
5. **Ada Multi-tenant Features**: Características del modelo segregado por cliente
6. **Ada Enterprise CTA**: Call-to-action para cotizaciones empresariales
7. **Ada Momentum Ecosystem**: Integración con ecosistema de innovación
8. **Ada Client Success**: Casos de éxito de transformación digital

### Opciones de Personalización
- Esquemas de color para tarjetas
- Tipos de animación configurables
- Estilos de badges tecnológicos
- Opciones de layout responsivo

## Configuración Avanzada

### Variables CSS Personalizables
```css
:root {
    --ada-primary-gradient: linear-gradient(135deg, #00d4aa 0%, #00b4d8 100%);
    --ada-secondary-gradient: linear-gradient(135deg, #0077b6 0%, #023e8a 100%);
    --ada-accent-gradient: linear-gradient(135deg, #38b000 0%, #006466 100%);
    /* ... más variables disponibles */
}
```

### JavaScript Configurations
```javascript
// Configuraciones disponibles en AdaTheme
AdaTheme.init({
    animationSpeed: 'normal',    // 'slow', 'normal', 'fast'
    particleCount: 20,           // Número de partículas tech
    enableParallax: true,        // Habilitar efectos parallax
    counterSpeed: 2000,          // Velocidad de contadores (ms)
    typewriterSpeed: 80          // Velocidad de typewriter (ms)
});
```

## Rendimiento

### Optimizaciones Incluidas
- **CSS optimizado**: Uso de CSS custom properties para mejor rendimiento
- **JavaScript modular**: Código organizado en módulos reutilizables
- **Lazy loading**: Carga diferida de imágenes y elementos pesados
- **Hardware acceleration**: Uso de `transform3d` para animaciones suaves
- **Debounced events**: Eventos de scroll optimizados con throttling

### Métricas de Rendimiento
- **First Contentful Paint**: < 1.5s
- **Largest Contentful Paint**: < 2.5s
- **Cumulative Layout Shift**: < 0.1
- **JavaScript Bundle**: ~25KB gzipped
- **CSS Bundle**: ~35KB gzipped

## Compatibilidad

### Navegadores Soportados
- **Chrome**: 90+
- **Firefox**: 88+
- **Safari**: 14+
- **Edge**: 90+
- **Mobile Safari**: 14+
- **Chrome Mobile**: 90+

### Odoo Compatibility
- **Odoo Community Edition**: V19
- **Odoo Enterprise**: V19 (compatible)
- **Website Builder**: Totalmente compatible
- **eCommerce**: Compatible con Odoo eCommerce
- **Blog**: Compatible con Odoo Blog

## Personalización

### Cambiar Colores de Marca
1. Editar `/static/src/css/ada_web_theme.css`
2. Modificar las variables CSS en `:root`
3. Actualizar los gradientes según necesidad
4. Reiniciar Odoo para aplicar cambios

### Agregar Nuevas Animaciones
```css
@keyframes mi-animacion-custom {
    0% { transform: translateY(0); opacity: 1; }
    50% { transform: translateY(-10px); opacity: 0.8; }
    100% { transform: translateY(0); opacity: 1; }
}

.mi-elemento-custom {
    animation: mi-animacion-custom 2s ease-in-out infinite;
}
```

### Personalizar Contenido
- Editar `/views/homepage.xml` para cambiar el contenido de la homepage
- Modificar `/views/footer.xml` para actualizar información de contacto
- Customizar `/views/snippets.xml` para agregar nuevos snippets

## Soporte y Mantenimiento

### Documentación
- **README**: Esta documentación completa
- **Código comentado**: Todo el código incluye comentarios explicativos
- **Odoo Documentation**: Compatible con documentación oficial de Odoo

### Issues Conocidos
- **Animaciones en IE**: Internet Explorer no soporta todas las animaciones modernas
- **Backdrop-filter**: Algunos navegadores antiguos no soportan backdrop-filter
- **Custom properties**: Fallbacks incluidos para navegadores sin soporte CSS custom properties

### Resolución de Problemas

#### Tema no aparece
1. Verificar que el módulo esté instalado correctamente
2. Limpiar caché del navegador
3. Verificar permisos de archivos estáticos
4. Revisar logs de Odoo para errores

#### Animaciones no funcionan
1. Verificar que JavaScript esté habilitado
2. Revisar consola del navegador para errores
3. Verificar compatibilidad del navegador
4. Comprobar que los assets se carguen correctamente

#### Responsive issues
1. Verificar viewport meta tag
2. Probar en dispositivos reales
3. Usar herramientas de desarrollo del navegador
4. Verificar breakpoints CSS

## Roadmap y Futuras Actualizaciones

### Próximas Versiones
- **v1.1**: Integración con Odoo eCommerce
- **v1.2**: Más snippets especializados para tech companies
- **v1.3**: Dark mode toggle
- **v1.4**: Integración con Odoo CRM para leads
- **v2.0**: Soporte para Odoo V20

### Funcionalidades Planificadas
- **A/B Testing**: Snippets con variaciones para testing
- **Analytics Integration**: Integración con Google Analytics 4
- **SEO Enhancements**: Mejoras adicionales de SEO
- **Performance Monitoring**: Métricas de rendimiento integradas

## Licencia

Este tema está licenciado bajo **LGPL-3** (GNU Lesser General Public License v3.0), igual que Odoo.

## Créditos

**Desarrollado para:** Ada Innovation Labs  
**Incubado por:** Momentum Incubadora de Impacto S.R.L.  
**Ubicación:** San José, Costa Rica  
**Año:** 2025  

---

**🇨🇷 Hecho con amor en Costa Rica para el futuro tecnológico del país**

---

## Contacto

**Ada Innovation Labs**  
📧 Email: info@adainnovationlabs.com  
📍 Ubicación: San José, Costa Rica  
🌐 Website: [adainnovationlabs.com](https://adainnovationlabs.com)  
🏢 Incubadora: Momentum Incubadora de Impacto S.R.L.  

**Momentum Incubadora de Impacto S.R.L.**  
🔗 Partnership: 45% participación en Ada Innovation Labs  
🚀 Ecosistema: Malapi, Buen Ride, y otros proyectos innovadores