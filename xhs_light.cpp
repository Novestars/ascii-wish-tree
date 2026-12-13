// Map the untone-mapped ASCII light field to an HLG 1000-nit reference display.
// Working values are cd/m2. Code, prompts and lettering stay at reading
// brightness.
#include <algorithm>
#include <cmath>
#include <cstdint>
using namespace std;
namespace {
constexpr int W = 1080, H = 1920, T = 1344, N = W * H, S = 65536;
float signal[S + 1], gain[S + 1], diffuse[256], normal[16385], spark[16385];
inline float lin(float t) {
  return t <= .04045f ? t / 12.92f : powf((t + .055f) / 1.055f, 2.4f);
}
inline float sat(float f) { return clamp(f, 0.f, 1.f); }
inline float sm(float t) {
  t = sat(t);
  return t * t * (3 - 2 * t);
}
struct Tables {
  Tables() {
    for (int i = 0; i <= S; i++) {
      float v = float(i) / S;
      signal[i] = v <= 1.f / 12
                      ? sqrtf(3 * v)
                      : .17883277f * logf(12 * v - .28466892f) + .55991073f;
      gain[i] = .001f * powf(max(v, .000001f), -1.f / 6.f);
    }
    for (int i = 0; i < 256; i++)
      diffuse[i] = lin(i / 255.f) * 161.f;
    for (int i = 0; i <= 16384; i++) {
      float power = i * .25f;
      normal[i] = lin(1 - expf(-power / 193)) * 202.f;
      float bright = max(0.f, power - 112.f) / 520.f;
      spark[i] = 633.f * (1.f - expf(-bright * bright));
    }
  }
} tables;
inline float E(float f) { return signal[int(sat(f) * S + .5f)]; }
inline float dither(uint32_t i) {
  i ^= i >> 16;
  i *= 0x7feb352d;
  i ^= i >> 15;
  i *= 0x846ca68b;
  i ^= i >> 16;
  return ((i & 65535) / 65535.f - .5f) * .76f;
}
} // namespace
extern "C" void hlg(const float *light, const uint8_t *ui, uint16_t *out) {
  float u[W], v[W];
  for (int y = 0; y < H; y += 2) {
    for (int row = y; row < y + 2; row++) {
      float k =
          .18f + .82f * sm((row - 192) / 72.f) * (1 - sm((row - 1162) / 49.f));
      for (int x = 0; x < W; x++) {
        int i = row * W + x;
        float r, g, b;
        if (row < T) {
          auto grade = [&](int j) {
            int ix = clamp(int(light[3 * i + j] * 4 + .5f), 0, 16384);
            return normal[ix] + k * spark[ix];
          };
          r = grade(0);
          g = grade(1);
          b = grade(2);
        } else {
          r = diffuse[ui[i * 3]];
          g = diffuse[ui[i * 3 + 1]];
          b = diffuse[ui[i * 3 + 2]];
        }
        float R = .627404f * r + .329283f * g + .043313f * b;
        float G = .069097f * r + .919540f * g + .011363f * b;
        float B = .016391f * r + .088013f * g + .895596f * b;
        const float L = .2627f * R + .678f * G + .0593f * B;
        float o = gain[clamp(int(L * S * .001f + .5f), 1, S)];
        R = E(R * o);
        G = E(G * o);
        B = E(B * o);
        float Y = .2627f * R + .678f * G + .0593f * B;
        out[i] = clamp(int(64.5f + 876 * Y + dither(i)), 64, 940);
        float U = (B - Y) / 1.8814f, V = (R - Y) / 1.4746f;
        if (row == y) {
          u[x] = U;
          v[x] = V;
        } else {
          u[x] += U;
          v[x] += V;
        }
      }
    }
    for (int x = 0; x < W; x += 2) {
      int j = y / 2 * (W / 2) + x / 2;
      auto uv = [&](float *p) {
        return clamp(
            int(512.5f + 112.f * (p[max(0, x - 1)] + 2 * p[x] + p[x + 1])), 64,
            960);
      };
      out[N + j] = uv(u);
      out[N + N / 4 + j] = uv(v);
    }
  }
}
