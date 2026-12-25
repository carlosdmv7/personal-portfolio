/* Shared behaviour for the portfolio. Everything here is progressive
   enhancement — the site is fully readable and navigable with JS disabled. */

// Experience accordion. The panels are open by default in CSS when JS is
// unavailable (see .no-js in styles.css), so nothing is hidden without a toggle.
function toggleExp(btn) {
    const item = btn.closest('.exp-item');
    const open = item.classList.toggle('open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
}

document.addEventListener('DOMContentLoaded', () => {
    document.documentElement.classList.remove('no-js');

    // Mark the section being read in the nav. Scrolling itself is CSS
    // (scroll-behavior), so links keep the URL hash and keyboard focus.
    const links = new Map([...document.querySelectorAll('.nav-links a[href^="#"]')]
        .map(a => [a.getAttribute('href').slice(1), a]));
    if (links.size && 'IntersectionObserver' in window) {
        const spy = new IntersectionObserver((entries) => {
            entries.forEach(({ target, isIntersecting }) => {
                const link = links.get(target.id);
                if (!link) return;
                if (isIntersecting) link.setAttribute('aria-current', 'true');
                else link.removeAttribute('aria-current');
            });
        }, { rootMargin: '-45% 0px -54% 0px' });   // a line across mid-screen
        document.querySelectorAll('main section[id]').forEach(s => spy.observe(s));
    }

    // Navbar background on scroll
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        const onScroll = () => navbar.classList.toggle('scrolled', window.scrollY > 60);
        window.addEventListener('scroll', onScroll, { passive: true });
        onScroll();
    }

    // Reveal on scroll (respects reduced-motion)
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const revealEls = document.querySelectorAll('[data-reveal]');
    if (reduceMotion || !('IntersectionObserver' in window)) {
        revealEls.forEach(el => el.classList.add('is-visible'));
    } else {
        const io = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) { entry.target.classList.add('is-visible'); io.unobserve(entry.target); }
            });
        }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
        revealEls.forEach(el => io.observe(el));
    }
});
