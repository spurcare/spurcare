// Preview only: marks each HTML element with the source line that made it, for "click to change".
import { Fragment, jsxDEV as real } from 'react/jsx-dev-runtime';

export { Fragment };
export function jsxDEV(type, props, key, isStatic, source, self) {
  if (typeof type === 'string' && source?.fileName && props && !('data-mk' in props)) {
    props = { ...props, 'data-mk': `${source.fileName}:${source.lineNumber}` };
  }
  return real(type, props, key, isStatic, source, self);
}
