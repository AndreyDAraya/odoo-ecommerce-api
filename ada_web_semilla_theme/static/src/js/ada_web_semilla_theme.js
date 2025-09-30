/**
 * Semilla Web Theme - Advanced JavaScript
 * Sophisticated technological interactions and effects
 */
// Polyfill for removed zoomOdoo plugin (Odoo 19+)
// Prevents errors from legacy views/snippets still calling it
if (typeof window.$ !== "undefined" && typeof $.fn.zoomOdoo === "undefined") {
    $.fn.zoomOdoo = function() {
        console.warn("zoomOdoo is deprecated in Odoo 19 – no-op fallback applied.");
        return this; // safely do nothing
    };
}

// Complete WebsiteSale override to prevent zoomOdoo calls
odoo.define('ada_web_semilla_theme.zoom_patch', function (require) {
    "use strict";
    
    var publicWidget = require('web.public.widget');
    
    // Check if WebsiteSale exists and override it completely
    if (publicWidget && publicWidget.registry) {
        // Wait for WebsiteSale to be available
        var originalWebsiteSale = null;
        
        // Try to get WebsiteSale with a timeout
        var attempts = 0;
        var maxAttempts = 50;
        var checkInterval = setInterval(function() {
            attempts++;
            if (publicWidget.registry.WebsiteSale || attempts >= maxAttempts) {
                clearInterval(checkInterval);
                
                if (publicWidget.registry.WebsiteSale) {
                    originalWebsiteSale = publicWidget.registry.WebsiteSale;
                    
                    // Complete override of WebsiteSale start method
                    originalWebsiteSale.include({
                        start: function () {
                            var self = this;
                            
                            // Define zoomOdoo for this widget's jQuery context
                            if (this.$ && typeof this.$.fn.zoomOdoo === "undefined") {
                                this.$.fn.zoomOdoo = function() {
                                    console.warn("zoomOdoo was removed in Odoo 19 – widget polyfill applied");
                                    return this;
                                };
                            }
                            
                            // Call the parent start method but skip any zoomOdoo initialization
                            var result = this._super.apply(this, arguments);
                            
                            // After parent initialization, clean up any zoom-related attributes
                            this.$('.zoomable img[data-zoom]').each(function() {
                                self.$(this).removeAttr('data-zoom').off('mouseenter mouseleave');
                            });
                            
                            return result;
                        }
                    });
                }
            }
        }, 100);
    }
    
    // Global fallback polyfill
    (function() {
        function ensureZoomOdoo() {
            if (typeof window.$ !== "undefined" && window.$.fn && typeof window.$.fn.zoomOdoo === "undefined") {
                window.$.fn.zoomOdoo = function() {
                    console.warn("zoomOdoo was removed in Odoo 19 – global polyfill applied");
                    return this;
                };
                return true;
            }
            return false;
        }
        
        // Apply immediately
        ensureZoomOdoo();
        
        // Apply on document ready
        if (typeof document !== "undefined") {
            document.addEventListener('DOMContentLoaded', ensureZoomOdoo);
        }
        
        // Apply on window load
        if (typeof window !== "undefined") {
            window.addEventListener('load', ensureZoomOdoo);
        }
    })();
});

document.addEventListener('DOMContentLoaded', function() {
    'use strict';

    // Initialize all Ada theme functionality
    AdaTheme.init();
});

const AdaTheme = {
    
    // Main initialization
    init: function() {
        this.initScrollEffects();
        this.initNavbarScroll();
        this.initAnimations();
        this.initCounters();
        this.initParallax();
        this.initTechEffects();
        this.initButtonEffects();
        this.initTypewriter();
        this.initProgressBar();
        this.initBackToTop();
        this.initLazyLoading();
    },

    // Advanced scroll effects
    initScrollEffects: function() {
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('visible');
                }
            });
        }, observerOptions);

        // Observe all fade-in elements
        document.querySelectorAll('.ada-fade-in').forEach(el => {
            observer.observe(el);
        });
    },

    // Navbar scroll effects
    initNavbarScroll: function() {
        const navbar = document.querySelector('.navbar');
        if (!navbar) return;

        let lastScrollY = window.scrollY;
        let ticking = false;

        const updateNavbar = () => {
            const scrollY = window.scrollY;
            
            if (scrollY > 100) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }

            // Hide/show navbar on scroll
            if (scrollY > lastScrollY && scrollY > 200) {
                navbar.style.transform = 'translateY(-100%)';
            } else {
                navbar.style.transform = 'translateY(0)';
            }

            lastScrollY = scrollY;
            ticking = false;
        };

        const requestTick = () => {
            if (!ticking) {
                requestAnimationFrame(updateNavbar);
                ticking = true;
            }
        };

        window.addEventListener('scroll', requestTick, { passive: true });
    },

    // Advanced animations
    initAnimations: function() {
        // Staggered animations for cards
        const cards = document.querySelectorAll('.ada-tech-card');
        cards.forEach((card, index) => {
            card.style.animationDelay = `${index * 0.1}s`;
            
            // Add hover ripple effect
            card.addEventListener('mouseenter', function(e) {
                this.style.transform = 'translateY(-10px) scale(1.02)';
            });

            card.addEventListener('mouseleave', function(e) {
                this.style.transform = 'translateY(0) scale(1)';
            });
        });

        // Floating elements animation
        const floatingElements = document.querySelectorAll('.ada-floating');
        floatingElements.forEach((element, index) => {
            element.style.animationDelay = `${index * 0.5}s`;
        });
    },

    // Animated counters
    initCounters: function() {
        const counters = document.querySelectorAll('.ada-counter');
        
        const animateCounter = (counter) => {
            const target = parseInt(counter.getAttribute('data-target'));
            const duration = 2000;
            const start = performance.now();
            
            const updateCounter = (currentTime) => {
                const elapsed = currentTime - start;
                const progress = Math.min(elapsed / duration, 1);
                
                // Easing function for smooth animation
                const easeOutQuart = 1 - Math.pow(1 - progress, 4);
                const current = Math.floor(easeOutQuart * target);
                
                counter.textContent = current.toLocaleString();
                
                if (progress < 1) {
                    requestAnimationFrame(updateCounter);
                }
            };
            
            requestAnimationFrame(updateCounter);
        };

        // Trigger counters when visible
        const counterObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting && !entry.target.classList.contains('counted')) {
                    entry.target.classList.add('counted');
                    animateCounter(entry.target);
                }
            });
        }, { threshold: 0.5 });

        counters.forEach(counter => {
            counterObserver.observe(counter);
        });
    },

    // Parallax effects
    initParallax: function() {
        const parallaxElements = document.querySelectorAll('[data-parallax]');
        
        const updateParallax = () => {
            const scrolled = window.pageYOffset;
            
            parallaxElements.forEach(element => {
                const rate = scrolled * -0.5;
                element.style.transform = `translateY(${rate}px)`;
            });
        };

        let ticking = false;
        const requestTick = () => {
            if (!ticking) {
                requestAnimationFrame(updateParallax);
                ticking = true;
            }
            ticking = false;
        };

        window.addEventListener('scroll', requestTick, { passive: true });
    },

    // Tech-specific effects
    initTechEffects: function() {
        // Matrix-like digital rain effect for hero section
        const createTechParticles = () => {
            const hero = document.querySelector('.ada-hero-section');
            if (!hero) return;

            for (let i = 0; i < 20; i++) {
                const particle = document.createElement('div');
                particle.className = 'ada-tech-particle';
                particle.style.cssText = `
                    position: absolute;
                    width: 2px;
                    height: 2px;
                    background: rgba(0, 212, 170, 0.8);
                    border-radius: 50%;
                    left: ${Math.random() * 100}%;
                    top: ${Math.random() * 100}%;
                    animation: ada-float ${3 + Math.random() * 4}s ease-in-out infinite;
                    animation-delay: ${Math.random() * 2}s;
                    pointer-events: none;
                `;
                
                hero.appendChild(particle);
            }
        };

        createTechParticles();

        // Glitch effect for tech elements
        const glitchElements = document.querySelectorAll('.ada-glitch');
        glitchElements.forEach(element => {
            setInterval(() => {
                if (Math.random() > 0.95) {
                    element.style.transform = `translateX(${Math.random() * 4 - 2}px)`;
                    setTimeout(() => {
                        element.style.transform = 'translateX(0)';
                    }, 100);
                }
            }, 100);
        });
    },

    // Advanced button effects
    initButtonEffects: function() {
        const buttons = document.querySelectorAll('.btn-ada-primary, .btn-ada-secondary');
        
        buttons.forEach(button => {
            // Ripple effect on click
            button.addEventListener('click', function(e) {
                const ripple = document.createElement('span');
                const rect = this.getBoundingClientRect();
                const size = Math.max(rect.width, rect.height);
                const x = e.clientX - rect.left - size / 2;
                const y = e.clientY - rect.top - size / 2;
                
                ripple.style.cssText = `
                    position: absolute;
                    width: ${size}px;
                    height: ${size}px;
                    left: ${x}px;
                    top: ${y}px;
                    background: rgba(255, 255, 255, 0.5);
                    border-radius: 50%;
                    transform: scale(0);
                    animation: ada-ripple 0.6s ease-out;
                    pointer-events: none;
                `;
                
                this.style.position = 'relative';
                this.style.overflow = 'hidden';
                this.appendChild(ripple);
                
                setTimeout(() => {
                    if (ripple.parentNode) {
                        ripple.parentNode.removeChild(ripple);
                    }
                }, 600);
            });

            // Magnetic effect
            button.addEventListener('mousemove', function(e) {
                const rect = this.getBoundingClientRect();
                const x = e.clientX - rect.left - rect.width / 2;
                const y = e.clientY - rect.top - rect.height / 2;
                
                this.style.transform = `translateY(-3px) translateX(${x * 0.1}px) translateY(${y * 0.1}px) scale(1.02)`;
            });

            button.addEventListener('mouseleave', function() {
                this.style.transform = 'translateY(0) translateX(0) scale(1)';
            });
        });
    },

    // Typewriter effect
    initTypewriter: function() {
        const typewriterElements = document.querySelectorAll('.ada-typewriter');
        
        typewriterElements.forEach(element => {
            const text = element.textContent;
            element.textContent = '';
            element.style.borderRight = '2px solid #00d4aa';
            
            let index = 0;
            const speed = parseInt(element.dataset.speed) || 100;
            
            const typeChar = () => {
                if (index < text.length) {
                    element.textContent += text.charAt(index);
                    index++;
                    setTimeout(typeChar, speed);
                } else {
                    // Blinking cursor effect
                    setInterval(() => {
                        element.style.borderRight = element.style.borderRight === 'none' 
                            ? '2px solid #00d4aa' 
                            : 'none';
                    }, 500);
                }
            };
            
            // Start typing when element is visible
            const observer = new IntersectionObserver((entries) => {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        setTimeout(typeChar, 500);
                        observer.unobserve(entry.target);
                    }
                });
            });
            
            observer.observe(element);
        });
    },

    // Progress bar
    initProgressBar: function() {
        const progressBar = document.createElement('div');
        progressBar.className = 'ada-scroll-progress';
        progressBar.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 0%;
            height: 3px;
            background: linear-gradient(90deg, #00d4aa 0%, #00b4d8 100%);
            z-index: 9999;
            transition: width 0.1s ease;
        `;
        
        document.body.appendChild(progressBar);
        
        const updateProgress = () => {
            const scrollTop = window.pageYOffset;
            const docHeight = document.documentElement.scrollHeight - window.innerHeight;
            const scrollPercent = (scrollTop / docHeight) * 100;
            
            progressBar.style.width = scrollPercent + '%';
        };
        
        window.addEventListener('scroll', updateProgress, { passive: true });
    },

    // Back to top button
    initBackToTop: function() {
        const backToTop = document.createElement('button');
        backToTop.className = 'ada-back-to-top';
        backToTop.innerHTML = '<i class="fas fa-chevron-up"></i>';
        backToTop.style.cssText = `
            position: fixed;
            bottom: 30px;
            right: 30px;
            width: 50px;
            height: 50px;
            background: linear-gradient(135deg, #00d4aa 0%, #00b4d8 100%);
            border: none;
            border-radius: 50%;
            color: white;
            font-size: 18px;
            cursor: pointer;
            opacity: 0;
            visibility: hidden;
            transform: scale(0.8);
            transition: all 0.3s ease;
            z-index: 9998;
            box-shadow: 0 4px 15px rgba(0, 212, 170, 0.3);
        `;
        
        document.body.appendChild(backToTop);
        
        // Show/hide based on scroll position
        window.addEventListener('scroll', () => {
            if (window.pageYOffset > 300) {
                backToTop.style.opacity = '1';
                backToTop.style.visibility = 'visible';
                backToTop.style.transform = 'scale(1)';
            } else {
                backToTop.style.opacity = '0';
                backToTop.style.visibility = 'hidden';
                backToTop.style.transform = 'scale(0.8)';
            }
        }, { passive: true });
        
        // Smooth scroll to top
        backToTop.addEventListener('click', () => {
            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            });
        });
        
        // Hover effects
        backToTop.addEventListener('mouseenter', () => {
            backToTop.style.transform = 'scale(1.1)';
            backToTop.style.boxShadow = '0 6px 20px rgba(0, 212, 170, 0.5)';
        });
        
        backToTop.addEventListener('mouseleave', () => {
            backToTop.style.transform = 'scale(1)';
            backToTop.style.boxShadow = '0 4px 15px rgba(0, 212, 170, 0.3)';
        });
    },

    // Lazy loading for images
    initLazyLoading: function() {
        const lazyImages = document.querySelectorAll('img[data-src]');
        
        const imageObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.classList.remove('lazy');
                    imageObserver.unobserve(img);
                }
            });
        });
        
        lazyImages.forEach(img => {
            imageObserver.observe(img);
        });
    }
};

// CSS animations to be injected
const adaAnimations = `
    @keyframes ada-ripple {
        to {
            transform: scale(4);
            opacity: 0;
        }
    }
    
    @keyframes ada-float {
        0%, 100% {
            transform: translateY(0px) rotate(0deg);
            opacity: 0.7;
        }
        50% {
            transform: translateY(-20px) rotate(180deg);
            opacity: 1;
        }
    }
    
    .ada-tech-particle {
        box-shadow: 0 0 10px rgba(0, 212, 170, 0.8);
    }
`;

// Inject animations
const style = document.createElement('style');
style.textContent = adaAnimations;
document.head.appendChild(style);

// Performance optimization - throttle scroll events
const throttle = (func, limit) => {
    let inThrottle;
    return function() {
        const args = arguments;
        const context = this;
        if (!inThrottle) {
            func.apply(context, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    }
};

// Utility function for smooth animations
const smoothAnimation = (element, properties, duration = 300) => {
    return new Promise(resolve => {
        const start = performance.now();
        const startValues = {};
        
        // Get initial values
        Object.keys(properties).forEach(prop => {
            startValues[prop] = parseFloat(getComputedStyle(element)[prop]) || 0;
        });
        
        const animate = (currentTime) => {
            const elapsed = currentTime - start;
            const progress = Math.min(elapsed / duration, 1);
            
            // Easing function
            const easeInOutCubic = progress < 0.5 
                ? 4 * progress * progress * progress 
                : 1 - Math.pow(-2 * progress + 2, 3) / 2;
            
            Object.keys(properties).forEach(prop => {
                const startValue = startValues[prop];
                const endValue = properties[prop];
                const currentValue = startValue + (endValue - startValue) * easeInOutCubic;
                element.style[prop] = currentValue + (prop.includes('opacity') ? '' : 'px');
            });
            
            if (progress < 1) {
                requestAnimationFrame(animate);
            } else {
                resolve();
            }
        };
        
        requestAnimationFrame(animate);
    });
};

// Export for external use
window.AdaTheme = AdaTheme;