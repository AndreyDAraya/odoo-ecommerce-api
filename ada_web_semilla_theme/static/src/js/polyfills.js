// Comprehensive zoomOdoo polyfill for Odoo 19+
// This ensures zoomOdoo is available before any widget tries to call it
(function() {
    'use strict';
    
    function defineZoomOdoo() {
        // Wait for jQuery to be available
        if (typeof window.$ !== 'undefined' && window.$.fn) {
            // Define the noop function
            window.$.fn.zoomOdoo = function() {
                console.warn("zoomOdoo was removed in Odoo 19 – using noop fallback");
                return this; // Return this for chaining
            };
            
            // Also remove any existing data-zoom attributes to prevent errors
            if (typeof document !== 'undefined') {
                try {
                    var zoomableImages = document.querySelectorAll('img[data-zoom]');
                    zoomableImages.forEach(function(img) {
                        img.removeAttribute('data-zoom');
                    });
                } catch (e) {
                    // Silent fail - don't break if DOM is not ready
                }
            }
            
            return true; // Successfully defined
        }
        return false; // jQuery not ready yet
    }

    // Immediate definition attempt
    defineZoomOdoo();
    
    // Define as soon as jQuery is available
    var jqueryCheck = setInterval(function() {
        if (defineZoomOdoo()) {
            clearInterval(jqueryCheck);
        }
    }, 50);
    
    // Clear the interval after 10 seconds max
    setTimeout(function() {
        clearInterval(jqueryCheck);
    }, 10000);

    // Standard event listeners
    if (typeof document !== 'undefined') {
        document.addEventListener("DOMContentLoaded", defineZoomOdoo);
        
        // MutationObserver to handle dynamically added images
        if (typeof MutationObserver !== 'undefined') {
            var observer = new MutationObserver(function(mutations) {
                mutations.forEach(function(mutation) {
                    if (mutation.type === 'childList') {
                        mutation.addedNodes.forEach(function(node) {
                            if (node.nodeType === 1) { // Element node
                                var zoomImages = node.querySelectorAll ? node.querySelectorAll('img[data-zoom]') : [];
                                Array.prototype.forEach.call(zoomImages, function(img) {
                                    img.removeAttribute('data-zoom');
                                });
                            }
                        });
                    }
                });
            });
            
            // Start observing once DOM is ready
            document.addEventListener('DOMContentLoaded', function() {
                observer.observe(document.body, { childList: true, subtree: true });
            });
        }
    }
    
    if (typeof window !== 'undefined') {
        window.addEventListener("load", defineZoomOdoo);
    }
    
})();