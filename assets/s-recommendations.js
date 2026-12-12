/**
 * <s-recommendations> — fills the "You may also like" region from Shopify's
 * product recommendations.
 *
 * The template declares {% partial 'product-recommendations' %} inside this
 * element; on a normal page view it is empty because `recommendations` is only
 * performed when the page is rendered through routes.product_recommendations_url.
 * This element fetches that partial from the recommendations URL in
 * [data-url] and applies it. If Shopify has nothing to recommend the partial
 * stays empty and the region takes no space.
 *
 * Required markup:
 *   [data-url] — routes.product_recommendations_url with product_id, limit and intent.
 */
import { partials } from '@shopify/partial-rendering';

class SRecommendations extends HTMLElement {
  #ac;

  connectedCallback() {
    const url = this.dataset.url;
    if (!url || this.querySelector('[data-recommendations-ready]')) return;
    this.#ac = new AbortController();
    this.#load(url);
  }

  disconnectedCallback() {
    this.#ac?.abort();
  }

  async #load(url) {
    try {
      const html = await partials.fetch('product-recommendations', { url, signal: this.#ac.signal });
      partials.apply(html);
    } catch (error) {
      if (error?.name === 'AbortError') return;
      console.error('[s-recommendations] Partial fetch failed:', error);
    }
  }
}

if (!customElements.get('s-recommendations')) {
  customElements.define('s-recommendations', SRecommendations);
}
