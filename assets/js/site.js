(function () {
  // Links to the old tabbed site still land in the right place.
  var moved = { portfolio: 'work', resume: 'about', blog: 'writing' };
  var to = document.getElementById(moved[location.hash.slice(1)]);
  if (to) to.scrollIntoView({ behavior: 'instant' });

  var chart = document.querySelector('.records');
  if (!chart) return;
  var squares = [].slice.call(chart.querySelectorAll('rect'));
  var button = chart.querySelector('button');

  // Scatter the squares over the same area, with every square on its own spot.
  function scatter() {
    var spots = squares.map(function (_, i) { return i; });
    for (var i = spots.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1)), t = spots[i]; spots[i] = spots[j]; spots[j] = t;
    }
    squares.forEach(function (sq, i) {
      var x = (spots[i] % 15) * 28 + Math.random() * 9, y = Math.floor(spots[i] / 15) * 34 + Math.random() * 14;
      sq.style.transform = 'translate(' + (x - sq.getAttribute('x')) + 'px,' + (y - sq.getAttribute('y')) + 'px)';
    });
    chart.classList.add('is-messy');
    button.textContent = 'Sort the records';
  }
  function sort() {
    squares.forEach(function (sq) { sq.style.transform = ''; });
    chart.classList.remove('is-messy');
    button.textContent = 'Mix them up again';
  }
  button.hidden = false;
  button.textContent = 'Mix them up';
  button.addEventListener('click', function () { chart.classList.contains('is-messy') ? sort() : scatter(); });
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) { scatter(); setTimeout(sort, 1100); }
})();
