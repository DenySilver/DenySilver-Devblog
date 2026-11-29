document.querySelectorAll('.img-compare').forEach(box => {
    const slider = box.querySelector('.compare-slider');
    const wrap = box.querySelector('.img-before-wrap');
    const handle = box.querySelector('.compare-handle');
    const beforeImg = wrap.querySelector('img');

    const sync = () => { beforeImg.style.width = box.offsetWidth + 'px'; };
    window.addEventListener('resize', sync);
    if (beforeImg.complete) sync(); else beforeImg.addEventListener('load', sync);

    slider.addEventListener('input', e => {
        const pos = e.target.value + '%';
        wrap.style.width = pos;
        handle.style.left = pos;
    });
});