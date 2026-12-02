// Arka planda süzülen uçak animasyonu (tüm sayfalarda, _Layout içindeki #sky-canvas üzerinde)
(function () {
    const canvas = document.getElementById('sky-canvas');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const PLANE_COUNT = 4;
    const SPAWN_INTERVAL_MS = 4000;
    const imageSources = ['/img/plane_bacground_01.png', '/img/plane_bacground_02.png'];

    const planeImages = imageSources.map(src => {
        const img = new Image();
        img.src = src;
        return img;
    });

    function resizeCanvas() {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
    }

    class Plane {
        constructor() {
            this.reset();
        }

        reset() {
            this.img = planeImages[Math.floor(Math.random() * planeImages.length)];
            this.size = Math.random() * 110 + 140;
            this.direction = Math.random() > 0.5 ? 1 : -1;
            this.x = this.direction === 1 ? -this.size - 100 : canvas.width + 100;
            this.y = Math.random() * (canvas.height * 0.8) + canvas.height * 0.1;
            this.speed = Math.random() * 1.2 + 0.6;
            this.opacity = Math.random() * 0.4 + 0.7;
        }

        update() {
            this.x += this.speed * this.direction;
            if (this.direction === 1 && this.x > canvas.width + 200) this.reset();
            if (this.direction === -1 && this.x < -this.size - 200) this.reset();
        }

        draw() {
            if (!this.img.complete) return;
            ctx.save();
            ctx.globalAlpha = this.opacity;

            if (this.direction === 1) {
                // Sağa giden uçağı yatay olarak aynala
                ctx.translate(this.x + this.size, this.y);
                ctx.scale(-1, 1);
                ctx.drawImage(this.img, 0, 0, this.size, this.size * 0.6);
            } else {
                ctx.drawImage(this.img, this.x, this.y, this.size, this.size * 0.6);
            }
            ctx.restore();
        }
    }

    const planes = [];

    function animate() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        for (const plane of planes) {
            plane.update();
            plane.draw();
        }
        requestAnimationFrame(animate);
    }

    window.addEventListener('resize', resizeCanvas);
    window.addEventListener('load', () => {
        resizeCanvas();
        // Uçakları aynı anda değil, aralıklarla gönder
        for (let i = 0; i < PLANE_COUNT; i++) {
            setTimeout(() => planes.push(new Plane()), i * SPAWN_INTERVAL_MS);
        }
        animate();
    });
})();
