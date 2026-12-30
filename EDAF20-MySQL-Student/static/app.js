/*
 * EDAF20 Database Technology
 * Lab 3 – Movie Booking System
 *
 * File: app.js
 * Author: Alma Orucevic-Alagic
 * 2026-11-10
 * Version: 1.0
 * Handles user interactions in the browser, communicates with
 * the Python web server and updates the displayed information
 * about movies, performances and ticket reservations.
 *
 * This file is provided and should not be modified.
 */
'use strict';

const $ = id => document.getElementById(id);
let token = sessionStorage.getItem('kinoSession') || '';
let state = null;
let busy = false;

function signOut() {
  token = '';
  state = null;
  sessionStorage.removeItem('kinoSession');
  $('profile').hidden = $('booking').hidden = true;
  $('welcome').hidden = false;
  $('user').value = $('login-error').textContent = '';
  $('rows').replaceChildren();
}

async function request(action, data = {}) {
  const response = await fetch('/api/' + action, {
    method: 'POST',
    headers: {'Content-Type': 'application/json', 'X-Session': token},
    body: JSON.stringify(data)
  });
  const result = await response.json();
  if (response.status === 401) signOut();
  if (!response.ok) throw new Error(result.error || 'Request failed.');
  return result;
}

function notify(message, error = false) {
  const box = state ? $('notice') : $('login-error');
  box.textContent = message;
  box.classList.toggle('error', error);
}

async function run(action) {
  if (busy) return;
  busy = true;
  notify('');
  document.body.setAttribute('aria-busy', 'true');
  document.querySelectorAll('button').forEach(button => button.disabled = true);
  try {
    await action();
  } catch (error) {
    notify(error instanceof TypeError ? 'Cannot reach the app. Check the VS Code terminal.' : error.message, true);
  } finally {
    busy = false;
    document.body.removeAttribute('aria-busy');
    document.querySelectorAll('button').forEach(button => button.disabled = false);
    $('buy').disabled = !(state?.show?.free_seats > 0);
  }
}

function choice(label, selected, callback) {
  const button = document.createElement('button');
  button.type = 'button';
  button.textContent = label;
  button.setAttribute('aria-pressed', String(selected));
  button.addEventListener('click', () => run(callback));
  return button;
}

function render(data) {
  state = data;
  $('welcome').hidden = true;
  $('profile').hidden = $('booking').hidden = false;
  $('who').textContent = data.user;
  $('titles').replaceChildren(...data.movies.map(movie =>
    choice(movie, movie === data.movie, () => view(movie, ''))));
  $('dates').replaceChildren(...data.dates.map(day =>
    choice(day, day === data.date, () => view(data.movie, day))));
  if (!data.movies.length) $('titles').textContent = 'No movies available.';
  if (!data.dates.length) $('dates').textContent = 'No dates available.';
  $('venue').textContent = data.show?.venue ?? '—';
  $('seats').textContent = data.show?.free_seats ?? '—';
  $('buy').textContent = !data.show ? 'Unavailable' : data.show.free_seats > 0 ? 'Book one ticket' : 'Sold out';
  $('total').textContent = data.reservations.length;
  $('empty').hidden = data.reservations.length > 0;
  $('tickets').hidden = !data.reservations.length;
  $('rows').replaceChildren();
  for (const ticket of [...data.reservations].reverse()) {
    const row = $('rows').insertRow();
    for (const text of ['#' + ticket.booking_id, ticket.movie_title, ticket.performance_date, ticket.theatre_name]) {
      row.insertCell().textContent = text;
    }
  }
}

async function view(movie = state?.movie || '', date = state?.date || '') {
  render(await request('view', {movie, date}));
}

$('login').addEventListener('submit', event => {
  event.preventDefault();
  run(async () => {
    const response = await request('login', {user: $('user').value.trim()});
    token = response.token;
    sessionStorage.setItem('kinoSession', token);
    render(response);
  });
});

$('buy').addEventListener('click', () => run(async () => {
  if (!(state?.show?.free_seats > 0)) return;
  const {movie, date} = state;
  let number;
  try {
    const result = await request('book', {movie, date});
    number = result.number;
  } catch (error) {
    if (token) {
      try { await view(movie, date); } catch { /* Retain the booking error. */ }
    }
    throw error;
  }
  const message = 'Booked #' + number + ' · ' + movie + ' · ' + date;
  try {
    await view(movie, date);
    notify(message);
  } catch {
    notify(message + '. Refresh your reservations before booking again.');
  }
}));

$('refresh').addEventListener('click', () => run(() => view()));
$('logout').addEventListener('click', () => run(async () => {
  try { await request('logout'); } finally { signOut(); }
}));
if (token) run(() => view());
