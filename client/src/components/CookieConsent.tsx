import { useEffect, useState } from 'react';

// RGPD CookieConsent — Volet 1 React CNR, mission t_639f45fd
// Aligné sur la clé/valeurs du statique (PR #345) pour éviter 2 bandeaux divergents
// - Clé localStorage : 'rgpd-consent-cnr-v1'
// - Valeurs : 'granted' | 'denied'
// Conformité : Google Consent Mode v2 (Consent Mode v2 = default denied + opt-in/out UI)
// GA4 : chargé seulement après consentement explicite (plus aucun tag pré-consentement).
const KEY = 'rgpd-consent-cnr-v1';
const STORAGES = [
  'ad_storage',
  'analytics_storage',
  'ad_user_data',
  'ad_personalization',
  'functionality_storage',
  'personalization_storage',
];

function applyConsent(value: 'granted' | 'denied') {
  if (typeof window === 'undefined') return;
  if (!window.gtag) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () {
      window.dataLayer.push(arguments);
    };
  }
  const payload: Record<string, string> = {};
  for (const k of STORAGES) payload[k] = value;
  window.gtag('consent', 'update', payload);
  if (value === 'granted' && !(window as any).__ga4Loaded) {
    (window as any).__ga4Loaded = 1;
    const g = document.createElement('script');
    g.async = true;
    g.onload = () => {
      window.gtag('js', new Date());
      window.gtag('config', 'G-VWSWFQB71H', {
        send_page_view: true,
        anonymize_ip: true,
        cookie_flags: 'SameSite=None;Secure',
      });
    };
    g.src = 'https://www.googletagmanager.com/gtag/js?id=G-VWSWFQB71H';
    document.head.appendChild(g);
  }
}

export default function CookieConsent() {
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem(KEY);
    if (saved === 'granted' || saved === 'denied') {
      // Choix déjà fait → propager à gtag (consent Mode v2 update)
      applyConsent(saved);
      return;
    }
    // Pas de choix → afficher après 400ms (UX : pas de flash initial)
    const t = setTimeout(() => setIsVisible(true), 400);
    return () => clearTimeout(t);
  }, []);

  const handleAccept = () => {
    localStorage.setItem(KEY, 'granted');
    applyConsent('granted');
    setIsVisible(false);
  };
  const handleDecline = () => {
    localStorage.setItem(KEY, 'denied');
    applyConsent('denied');
    setIsVisible(false);
  };

  if (!isVisible) return null;
  return (
    <div
      role="region"
      aria-label="Consentimento de cookies"
      style={{
        position: 'fixed',
        bottom: 0,
        left: 0,
        right: 0,
        zIndex: 9999,
        background: 'rgba(17, 24, 39, 0.97)',
        color: '#f3f4f6',
        padding: '14px 18px',
        display: 'flex',
        flexWrap: 'wrap',
        gap: 12,
        alignItems: 'center',
        justifyContent: 'center',
        fontSize: 14,
        lineHeight: 1.45,
      }}
    >
      <div style={{ flex: 1, minWidth: 220 }}>
        <strong>Cookies e análise de utilização.</strong> Utilizamos cookies para analisar a
        utilização do site (Google Analytics) e melhorar o serviço. Pode aceitar ou recusar —
        a sua escolha é livre.{' '}
        <a
          href="/politica-cookies"
          style={{ color: '#7dd3fc', textDecoration: 'underline', marginLeft: 4 }}
        >
          Política de cookies
        </a>
      </div>
      <div style={{ display: 'flex', gap: 10, flexShrink: 0 }}>
        <button
          id="rgpd-accept-cnr"
          type="button"
          onClick={handleAccept}
          style={{
            background: '#2193b0',
            color: '#fff',
            border: 0,
            padding: '10px 18px',
            borderRadius: 6,
            fontWeight: 700,
            cursor: 'pointer',
            fontSize: 14,
          }}
        >
          Aceitar
        </button>
        <button
          id="rgpd-reject-cnr"
          type="button"
          onClick={handleDecline}
          style={{
            background: '#2193b0',
            color: '#fff',
            border: 0,
            padding: '10px 18px',
            borderRadius: 6,
            fontWeight: 700,
            cursor: 'pointer',
            fontSize: 14,
          }}
        >
          Recusar
        </button>
      </div>
    </div>
  );
}

// Étend l'interface Window pour TypeScript
declare global {
  interface Window {
    gtag: (...args: any[]) => void;
    dataLayer: any[];
  }
}
