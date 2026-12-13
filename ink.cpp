#include <algorithm>
#include <cmath>
extern "C" void ink(float *frame, int w, int h, const float *atlas, int D,
                    int n, const float *points) {
  for (int p = 0; p < n; p++, points += 6) {
    float x = points[0], y = points[1], r = points[2], g = points[3],
          b = points[4];
    if (r + g + b < 1 || x < 0 || x >= w || y < 0 || y >= h)
      continue;
    int xx = int(x), yy = int(y);
    float fx = x - xx, fy = y - yy;
    const float *m = atlas + int(points[5]) * D * D;
    for (int j = 0; j < D; j++) {
      int v = j + yy - D / 2;
      if (v < 0 || v >= h - 1)
        continue;
      for (int i = 0; i < D; i++) {
        int u = i + xx - D / 2;
        float a = m[j * D + i];
        if (a == 0 || u < 0 || u >= w - 1)
          continue;
        float *pix = frame + 3 * (v * w + u);
        float top = a * (1 - fy), bot = a * fy;
        for (int k = 0; k < 3; k++) {
          float c = points[2 + k];
          pix[k] += c * (top * (1 - fx));
          pix[k + 3] += c * top * fx;
          pix[k + w * 3] += c * (bot * (1 - fx));
          pix[k + w * 3 + 3] += c * bot * fx;
        }
      }
    }
  }
}
