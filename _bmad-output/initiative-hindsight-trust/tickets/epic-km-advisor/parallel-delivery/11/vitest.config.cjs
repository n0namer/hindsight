const { defineConfig } = require("vitest/config");
module.exports = defineConfig({
  test: {
    include: ["*.test.ts"],
    testTimeout: 30_000,
  },
});
