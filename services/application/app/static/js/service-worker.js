self.addEventListener('install', function (event) {
    event.waitUntil(
        caches.open('app-cache').then(function (cache) {
            return cache.addAll([
                '/',
                '/account',
                '/calendar/1/0',
                '/dashboard',
                '/favorite',
                '/static/images/apple-touch-icon.png',
                '/static/js/main.js',
                '/static/js/payment.js',
                '/static/css/main.css',
                '/static/css/app.css',
                '/static/css/calendar.css',
                '/static/css/central.css',
                'https://cdn.jsdelivr.net/npm/bootstrap@5.3.0-alpha1/dist/css/bootstrap.min.css',
                'https://code.jquery.com/jquery-3.6.4.min.js',
                'https://cdn.jsdelivr.net/npm/bootstrap@5.3.0-alpha1/dist/js/bootstrap.bundle.min.js',
                'https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500&display=swap',
                'https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.3/font/bootstrap-icons.css',
            ]);
        })
    );
});

self.addEventListener('fetch', function (event) {
    event.respondWith(
        caches.match(event.request).then(function (response) {
            if (response) {
                return response;
            }
            return fetch(event.request);
        })
    );
});
