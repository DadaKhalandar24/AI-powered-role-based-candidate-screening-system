# Full Stack Development Knowledge Base

## Modern Frontend Architecture

### Virtual DOM & React Reconciliation
- **Virtual DOM**: In-memory lightweight copy of the real DOM tree. React updates the Virtual DOM first, compares it with the previous snapshot (Diffing Algorithm), and applies minimum batch updates to the real DOM (Reconciliation).
- **React Fiber**: Re-implemented core architecture enabling incremental rendering. Divides rendering work into units of work (fibers) that can be paused, aborted, or reused to keep the main thread responsive.
- **Key Prop Requirement**: Keys provide stable identities to list elements across renders. Missing or unstable keys (e.g., using array indexes) cause unnecessary DOM nodes teardown and state bugs.

### State Management Paradigms
- **Local Component State (`useState`, `useReducer`)**: Encapsulated within single components or subtrees.
- **Global Context (`Context API`)**: Avoids prop drilling by broadcasting state changes, but can trigger re-renders across all consuming components if state objects aren't memoized.
- **Global State Libraries (Redux Toolkit, Zustand)**: Centralized immutable state stores with explicit state transition actions and selector subscriptions to minimize re-render scopes.
- **Server State Caching (TanStack Query / React Query)**: Handles asynchronous API state fetching, caching, deduplication, optimistic updates, and background revalidation.

---

## Web Performance & Rendering Strategies

### Rendering Architectures
- **Client-Side Rendering (CSR)**: Single HTML shell loaded; JavaScript executes in browser to construct DOM. Slow Initial Page Load / First Contentful Paint (FCP), bad SEO out of the box.
- **Server-Side Rendering (SSR)**: Dynamic HTML generated per-request on server and hydrated on client. Excellent SEO and fast FCP, but higher Server Response Time (TTFB).
- **Static Site Generation (SSG)**: HTML pages built at compile time. Ultra-fast CDN distribution, ideal for static content.
- **Incremental Static Regeneration (ISR)**: Next.js paradigm allowing static pages to be regenerated in background per route without rebuilding the entire application.

### Core Web Vitals Optimization
- **Largest Contentful Paint (LCP)**: Time taken to render the largest visible element. Optimized by preloading key images, using modern formats (WebP/AVIF), and optimizing critical render path.
- **Interaction to Next Paint (INP)**: Measures overall page responsiveness to user actions. Optimized by splitting heavy JS bundles via Dynamic Import (`React.lazy`), deferring non-critical scripts, and avoiding main-thread blocking synchronous tasks.
- **Cumulative Layout Shift (CLS)**: Visual stability metric. Optimized by setting explicit width/height on images and reserving layout spaces for dynamic content.

---

## Full Stack Web Security & Protocols

### Web Application Security Controls
- **Cross-Site Scripting (XSS)**: Injection attack executing malicious client-side JS. Mitigated by escaping output, using React's auto-escaping, enforcing strict Content Security Policy (CSP) headers, and avoiding `dangerouslySetInnerHTML`.
- **Cross-Site Request Forgery (CSRF)**: Unauthorized commands submitted from a trusted user site. Mitigated by `SameSite` cookie flags (Strict/Lax), Anti-CSRF tokens, and checking `Origin`/`Referer` headers.
- **CORS (Cross-Origin Resource Sharing)**: Browser security mechanism enforcing Same-Origin Policy (SOP). Preflight HTTP `OPTIONS` requests verify allowed methods and headers before sending cross-origin requests.

### Client-Server Communication Protocols
- **HTTP/1.1 vs HTTP/2 vs HTTP/3**:
  - **HTTP/1.1**: Head-of-line blocking; requires separate TCP connections or domain sharding.
  - **HTTP/2**: Binary framing, header compression (HPACK), and TCP connection multiplexing.
  - **HTTP/3**: Built on QUIC (UDP-based protocol) eliminating TCP Head-of-line blocking for packet loss recovery.
- **WebSockets**: Persistent, bi-directional full-duplex TCP connection established via HTTP upgrade request. Ideal for real-time chat, notifications, and live dashboards.
