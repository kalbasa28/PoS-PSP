module.exports = {
  api: {
    input: "../docs/openapi.yaml",
    output: {
      target: "./src/api/generated.ts",
      client: "axios",
      httpClient: "axios",
      prettier: true,
      override: {
        mutator: {
          path: "./src/api/axios-instance.ts",
          name: "axiosInstance",
        },
      },
    },
  },
};
