// F3 (or a picture's button): every picture as the game's 3D view or its original 2D one, the same moment of the level.
const root = document.documentElement;
root.classList.add('on');
const buttons = [...document.querySelectorAll('.v2')].map(picture => {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'view';
  button.innerHTML = '<kbd>F3</kbd> <span>See it in 2D</span>';
  button.addEventListener('click', turn);
  picture.after(button);
  return button;
});

function turn() {
  const flat = root.classList.toggle('flat');
  for (const button of buttons)
    button.querySelector('span').textContent = flat ? 'See it in 3D' : 'See it in 2D';
}
addEventListener('keydown', e => {
  if (e.key === 'F3' && !e.ctrlKey && !e.metaKey && !e.altKey && !e.shiftKey) {
    e.preventDefault();
    if (!e.repeat) turn();
  }
});

// The flight plays while it is on the screen, unless less motion is asked for.
const video = document.querySelector('video');
if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
  new IntersectionObserver(([v]) => {
    if (v.isIntersecting) video.play().catch(() => {});
    else video.pause();
  }, { threshold: 0.4 }).observe(video);
}
