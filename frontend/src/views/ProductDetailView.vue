<template>
  <section dir="rtl" lang="fa" class="min-h-screen bg-[var(--brand-sand)]">
    <div class="mx-auto w-full max-w-5xl px-6 py-10">
      <div v-if="product" class="grid gap-8 md:grid-cols-2">
        <div class="relative overflow-hidden rounded-3xl bg-white shadow-sm">
          <img
            v-if="product.image"
            :src="product.image"
            :alt="product.name"
            class="h-full w-full object-cover"
          />
          <div
            v-else
            class="flex h-96 items-center justify-center text-sm text-slate-400"
          >
            بدون تصویر
          </div>
          <div
            v-if="!isInStock"
            class="absolute inset-0 flex items-center justify-center bg-slate-900/50 text-sm font-semibold text-white"
          >
            ناموجود
          </div>
        </div>
        <div class="flex flex-col gap-4">
          <div>
            <p class="text-xs uppercase tracking-wide text-slate-500">
              {{ product.category_name || "بدون دسته‌بندی" }}
            </p>
            <h1 class="mt-2 text-3xl font-semibold text-slate-900">
              {{ product.name }}
            </h1>
            <p class="mt-2 text-sm text-slate-600">
              {{ product.description }}
            </p>
          </div>
          <div class="grid gap-4 rounded-2xl border border-slate-200 bg-white/80 p-4 text-sm text-slate-700">
            <label class="text-xs font-semibold uppercase text-slate-500">
              انتخاب سایز
              <select
                v-model="selectedSize"
                class="mt-2 w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700"
              >
                <option value="">انتخاب کنید</option>
                <option v-for="size in sizeOptions" :key="size" :value="size">
                  {{ size }}
                </option>
              </select>
            </label>
            <label class="text-xs font-semibold uppercase text-slate-500">
              انتخاب رنگ
              <select
                v-model="selectedColor"
                class="mt-2 w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700"
                :disabled="!selectedSize"
              >
                <option value="">انتخاب کنید</option>
                <option v-for="color in colorOptions" :key="color" :value="color">
                  {{ color }}
                </option>
              </select>
            </label>
            <div class="flex flex-wrap gap-2 text-xs text-slate-600">
              <span class="rounded-full bg-white px-3 py-1 shadow-sm">
                موجودی: {{ selectedStock }}
              </span>
              <span
                class="rounded-full px-3 py-1 shadow-sm"
                :class="isInStock ? 'bg-emerald-50 text-emerald-700' : 'bg-rose-50 text-rose-600'"
              >
                {{ isInStock ? "موجود" : "ناموجود" }}
              </span>
            </div>
          </div>
          <div class="flex items-center gap-4">
            <span class="text-2xl font-semibold text-slate-900">
              {{ priceLabel }} تومان
            </span>
            <button
              class="rounded-lg bg-slate-900 px-5 py-2 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:bg-slate-300"
              :disabled="!canAddToCart"
              @click="handleAddToCart"
            >
              {{ canAddToCart ? "افزودن به سبد خرید" : "ناموجود" }}
            </button>
          </div>
        </div>
      </div>
      <div v-else class="text-sm text-slate-500">در حال بارگذاری محصول...</div>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, ref, watch } from "vue";
import { useRoute } from "vue-router";
import { useCartStore } from "@/stores/cart";

const route = useRoute();
const cart = useCartStore();

onMounted(async () => {
  if (!cart.products.length) {
    await cart.fetchProducts();
  }
});

const product = computed(() =>
  cart.products.find((item) => String(item.id) === String(route.params.id))
);

const variants = computed(() => product.value?.variants || []);
const selectedSize = ref("");
const selectedColor = ref("");

watch(
  variants,
  (list) => {
    if (!list.length) {
      selectedSize.value = "";
      selectedColor.value = "";
      return;
    }
    const sizeWithStock = list.find((item) => Number(item.stock) > 0);
    selectedSize.value = sizeWithStock?.size || list[0].size || "";
  },
  { immediate: true }
);

watch(selectedSize, (value) => {
  if (!value) {
    selectedColor.value = "";
    return;
  }
  const candidates = variants.value.filter((item) => item.size === value);
  const inStock = candidates.find((item) => Number(item.stock) > 0);
  selectedColor.value = (inStock || candidates[0])?.color || "";
});

const sizeOptions = computed(() =>
  Array.from(new Set(variants.value.map((item) => item.size)))
);

const colorOptions = computed(() =>
  Array.from(
    new Set(
      variants.value
        .filter((item) => (selectedSize.value ? item.size === selectedSize.value : true))
        .map((item) => item.color)
    )
  )
);

const selectedVariant = computed(() =>
  variants.value.find(
    (item) => item.size === selectedSize.value && item.color === selectedColor.value
  )
);

const selectedStock = computed(() => Number(selectedVariant.value?.stock || 0));
const isInStock = computed(() => selectedStock.value > 0);
const canAddToCart = computed(
  () => Boolean(selectedVariant.value) && isInStock.value
);

const priceLabel = computed(() => {
  if (!selectedVariant.value) {
    if (!variants.value.length) {
      return formatPrice(product.value?.price || 0);
    }
    const prices = variants.value.map((item) => Number(item.price || 0));
    const minPrice = Math.min(...prices);
    const maxPrice = Math.max(...prices);
    if (minPrice === maxPrice) {
      return formatPrice(minPrice);
    }
    return `${formatPrice(minPrice)} تا ${formatPrice(maxPrice)}`;
  }
  return formatPrice(selectedVariant.value.price);
});

const handleAddToCart = () => {
  if (!canAddToCart.value || !product.value || !selectedVariant.value) {
    return;
  }
  cart.addToCart(product.value, selectedVariant.value);
};

const formatPrice = (value) => {
  const price = Number(value);
  if (Number.isNaN(price)) {
    return "0.00";
  }
  return price.toFixed(2);
};
</script>
