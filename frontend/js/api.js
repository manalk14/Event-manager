/**
 * api.js  –  Central REST API helper
 * All fetch calls go through here.
 * BASE_URL points to the Django dev server.
 */

const BASE_URL = 'http://127.0.0.1:8000/api';

async function request(method, path, body = null) {
    // Attach auth headers: prefer JWT access token; fall back to session cookies.
    const access = getStoredAccessToken();
    const headers = { 'Content-Type': 'application/json' };
    if (access) headers['Authorization'] = `Bearer ${access}`;

    const opts = {
        method,
        credentials: 'include',           // still include cookies for session fallback
        headers,
    };
    if (body) opts.body = JSON.stringify(body);

    // If using session auth (no JWT), include CSRF token for non-GET requests
    if (!access && method !== 'GET') {
        const csrftoken = getCookie('csrftoken');
        if (csrftoken) opts.headers['X-CSRFToken'] = csrftoken;
    }

    let res = await fetch(BASE_URL + path, opts);
    // If unauthorized and we have a refresh token, try refreshing JWT and retry once
    if (res.status === 401 && localStorage.getItem('em_refresh')) {
        try {
            const newAccess = await jwtRefresh();
            // update Authorization header and retry
            opts.headers['Authorization'] = `Bearer ${newAccess}`;
            res = await fetch(BASE_URL + path, opts);
        } catch (err) {
            // refresh failed — clear tokens and continue to error handling
            clearTokens();
        }
    }
    // If the response is 401/403 due to an invalid/expired token and this was a GET,
    // clear stored tokens and retry once without Authorization so public GETs still work.
    if ((res.status === 401 || res.status === 403) && access && method === 'GET') {
        clearTokens();
        delete opts.headers['Authorization'];
        res = await fetch(BASE_URL + path, opts);
    }
    const data = await res.json().catch(() => ({}));

    if (!res.ok) {
        // Collect all error messages from DRF into a single string
        const msgs = Object.values(data).flat().join(' | ');
        throw new Error(msgs || `HTTP ${res.status}`);
    }
    return data;
}

const api = {
    // ── Auth ────────────────────────────────────────────────────
    // Try JWT login first, fall back to session login
    login:          async (username, password) => {
                        try {
                            await jwtLogin(username, password);
                            // fetch user profile using JWT
                            const user = await request('GET', '/auth/me/');
                            saveUser(user);
                            return user;
                        } catch (err) {
                            // fallback to session-based login
                            const resp = await request('POST', '/auth/login/', { username, password });
                            saveUser(resp.user);
                            return resp.user;
                        }
                    },
    logout:         ()                    => request('POST', '/auth/logout/'),
    register:       (data)                => request('POST', '/auth/register/', data),
    checkUsername:  (username)            => request('GET',  `/auth/check-username/?username=${username}`),
    getMe:          ()                    => request('GET',  '/auth/me/'),
    updateMe:       (data)                => request('PUT',  '/auth/me/',       data),
    changePassword: (old_password, new_password) =>
                        request('POST', '/auth/change-password/', { old_password, new_password }),

    // ── Teacher: user management ─────────────────────────────────
    addTeacher:     (data)   => request('POST', '/auth/teachers/',            data),
    listStudents:   ()       => request('GET',  '/auth/students/'),
    blockStudent:   (id)     => request('POST', `/auth/students/${id}/block/`),
    unblockStudent: (id)     => request('POST', `/auth/students/${id}/unblock/`),

    // ── Events ──────────────────────────────────────────────────
    getEvents:      ()       => request('GET',  '/events/'),
    getEvent:       (id)     => request('GET',  `/events/${id}/`),
    createEvent:    (data)   => request('POST', '/events/',        data),
    updateEvent:    (id, data) => request('PUT', `/events/${id}/`, data),
    deleteEvent:    (id)     => request('DELETE',`/events/${id}/`),

    // ── Schedules ────────────────────────────────────────────────
    addSchedule:    (eventId, data) => request('POST', `/events/${eventId}/schedules/`, data),
    deleteSchedule: (id)            => request('DELETE', `/events/schedules/${id}/`),

    // ── Registrations ────────────────────────────────────────────
    registerForEvent:       (eventId, data) => request('POST', `/events/${eventId}/register/`, data),
    myRegistrations:        ()              => request('GET',  '/events/my-registrations/'),
    allRegistrations:       (eventId = '')  => request('GET',  `/events/registrations/${eventId ? '?event=' + eventId : ''}`),
    approveRegistration:    (id, note = '') => request('POST', `/events/registrations/${id}/approve/`, { note }),
    rejectRegistration:     (id, note = '') => request('POST', `/events/registrations/${id}/reject/`,  { note }),

    // ── Results ──────────────────────────────────────────────────
    publishResult: (regId, data) => request('POST', `/events/registrations/${regId}/result/`, data),
};

// Store the logged-in user in localStorage for UI use
function saveUser(user) { localStorage.setItem('em_user', JSON.stringify(user)); }
function getUser()      { try { return JSON.parse(localStorage.getItem('em_user')); } catch { return null; } }
function clearUser()    { localStorage.removeItem('em_user'); }

// Redirect helper
function redirect(page) { window.location.href = page; }


// ── JWT helpers & token storage ─────────────────────────────────────────────
// Token storage notes:
// - Access token is stored in memory and localStorage to survive refreshes.
// - Refresh token (if stored) is kept in localStorage here for simplicity,
//   but storing refresh tokens in httpOnly cookies is more secure.

let _accessToken = null;

function saveTokens(tokens) {
    if (tokens.access) {
        _accessToken = tokens.access;
        localStorage.setItem('em_access', tokens.access);
    }
    if (tokens.refresh) {
        localStorage.setItem('em_refresh', tokens.refresh);
    }
}

function getStoredAccessToken() {
    if (_accessToken) return _accessToken;
    const t = localStorage.getItem('em_access');
    if (t) _accessToken = t;
    return _accessToken;
}

function clearTokens() {
    _accessToken = null;
    localStorage.removeItem('em_access');
    localStorage.removeItem('em_refresh');
}

async function jwtLogin(username, password) {
    const res = await fetch(BASE_URL + '/token/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password }),
    });
    if (!res.ok) throw new Error('JWT login failed');
    const data = await res.json();
    saveTokens(data);
    return data;
}

async function jwtRefresh() {
    const refresh = localStorage.getItem('em_refresh');
    if (!refresh) throw new Error('No refresh token');
    const res = await fetch(BASE_URL + '/token/refresh/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh }),
    });
    if (!res.ok) throw new Error('Refresh failed');
    const data = await res.json();
    saveTokens({ access: data.access });
    return data.access;
}

// Simple cookie reader used to fetch CSRF token
function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(';').shift();
    return null;
}

// Export token helpers for debugging or advanced use
window.apiTokenHelpers = {
    saveTokens,
    getStoredAccessToken,
    clearTokens,
    jwtLogin,
    jwtRefresh,
};
