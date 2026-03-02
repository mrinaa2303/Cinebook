// ═══════════════════════════════
//  CineBook — Main JS
// ═══════════════════════════════

// Nav toggle (mobile)
function toggleNav() {
    const links = document.querySelector('.nav-links');
    if (links) links.classList.toggle('open');
}

// Toggle password visibility
function togglePassword(id) {
    const input = document.getElementById(id);
    if (!input) return;
    input.type = input.type === 'password' ? 'text' : 'password';
}

// Auto-dismiss flash messages
document.addEventListener('DOMContentLoaded', () => {
    const flashes = document.querySelectorAll('.flash');
    flashes.forEach(f => {
        setTimeout(() => {
            f.style.opacity = '0';
            f.style.transform = 'translateX(100%)';
            f.style.transition = 'all 0.4s';
            setTimeout(() => f.remove(), 400);
        }, 4000);
    });

    // Payment option selector
    document.querySelectorAll('.payment-option').forEach(opt => {
        opt.addEventListener('click', () => {
            document.querySelectorAll('.payment-option').forEach(o => o.classList.remove('selected'));
            opt.classList.add('selected');
            const radio = opt.querySelector('input[type=radio]');
            if (radio) radio.checked = true;
        });
    });

    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(a => {
        a.addEventListener('click', e => {
            e.preventDefault();
            const target = document.querySelector(a.getAttribute('href'));
            if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
    });

    // Add ripple effect to buttons
    document.querySelectorAll('.btn-auth, .btn-confirm, .btn-pay, .btn-primary').forEach(btn => {
        btn.addEventListener('click', function(e) {
            const circle = document.createElement('span');
            const diameter = Math.max(this.clientWidth, this.clientHeight);
            circle.style.cssText = `
                position:absolute; border-radius:50%; transform:scale(0);
                animation: ripple 0.4s linear; background: rgba(255,255,255,0.25);
                width:${diameter}px; height:${diameter}px;
                left:${e.clientX - this.getBoundingClientRect().left - diameter/2}px;
                top:${e.clientY - this.getBoundingClientRect().top - diameter/2}px;
                pointer-events:none;
            `;
            this.style.position = 'relative';
            this.style.overflow = 'hidden';
            this.appendChild(circle);
            setTimeout(() => circle.remove(), 400);
        });
    });
    
    // Add ripple animation
    if (!document.getElementById('ripple-style')) {
        const style = document.createElement('style');
        style.id = 'ripple-style';
        style.textContent = '@keyframes ripple { to { transform: scale(4); opacity: 0; } }';
        document.head.appendChild(style);
    }
});

// Image lazy load with fade
document.addEventListener('DOMContentLoaded', () => {
    const imgs = document.querySelectorAll('img[loading="lazy"]');
    imgs.forEach(img => {
        img.style.opacity = '0';
        img.style.transition = 'opacity 0.4s';
        img.addEventListener('load', () => { img.style.opacity = '1'; });
        if (img.complete) img.style.opacity = '1';
    });
});

// Keyboard shortcuts
document.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
        // Close flash messages
        document.querySelectorAll('.flash').forEach(f => f.remove());
        // Close mobile nav
        const links = document.querySelector('.nav-links');
        if (links) links.classList.remove('open');
    }
});
