module.exports = {
  api: {
    input: "../docs/openapi.yaml",
    output: {
      target: "./src/api/generated.ts",
      client: "axios",
      httpClient: "axios",
      prettier: true,
      override: {
        addTrailingSlash: true,
        mutator: {
          path: "./src/api/orval-mutator.ts",
          name: "axiosInstance",
        },
      },
    },
  },
};
