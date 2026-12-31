export default {
  experimental: { proxyTimeout: 180000 },
  async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: (process.env.API_URL || "http://api:8000") + "/api/:path*",
      },
    ];
  },
};
