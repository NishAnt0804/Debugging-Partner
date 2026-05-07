// Cypress E2E Support File
// Add custom commands and global configuration here.

Cypress.on('uncaught:exception', (err) => {
  // Don't fail tests on unhandled exceptions from third-party libraries
  if (err.message.includes('ResizeObserver')) return false;
  return true;
});
