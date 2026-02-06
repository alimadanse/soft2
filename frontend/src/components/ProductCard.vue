<template>
  <article
    class="group relative overflow-hidden rounded-3xl border border-slate-200 bg-gradient-to-br from-amber-50 via-white to-slate-50 shadow-sm transition hover:-translate-y-0.5 hover:shadow-lg"
  >
    <div class="relative aspect-[4/5] w-full bg-slate-100">
      <img
        v-if="product.image"
        :src="product.image"
        :alt="product.name"
        class="h-full w-full object-cover"
      />
      <div
        v-else
        class="flex h-full w-full items-center justify-center text-sm text-slate-400"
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
    <div class="p-4">
      <div class="flex items-start justify-between gap-3">
        <div>
          <p class="text-xs uppercase tracking-wide text-slate-500">
            {{ product.category_name || "بدون دسته‌بندی" }}
          </p>
          <h3 class="text-lg font-semibold text-slate-900">
            {{ product.name }}
          </h3>
        </div>
        <div class="flex flex-col items-end gap-1">
          <span
            class="rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-700"
          >
            {{ formatPrice(product.price) }} تومان
          </span>
          <span
            class="rounded-full px-3 py-1 text-[11px] font-semibold"
            :class="isInStock ? 'bg-emerald-50 text-emerald-700' : 'bg-rose-50 text-rose-600'"
          >
            {{ stockLabel }}
          </span>
        </div>
      </div>
      <p class="mt-2 text-sm text-slate-600">
        {{ product.description }}
      </p>
      <div class="mt-3 flex flex-wrap gap-2 text-xs text-slate-600">
        <span class="rounded-full bg-white/80 px-2 py-1">
          سایز: {{ product.size }}
        </span>
        <span class="rounded-full bg-white/80 px-2 py-1">
          رنگ: {{ product.color }}
        </span>
        <span class="rounded-full bg-white/80 px-2 py-1">
          موجودی: {{ product.stock }}
        </span>
      </div>
      <button
        class="mt-4 w-full rounded-lg bg-slate-900 px-4 py-2 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:bg-slate-300"
        :disabled="!isInStock"
        @click="addToCart"
      >
        {{ isInStock ? "افزودن به سبد خرید" : "ناموجود" }}
      </button>
    </div>
  </article>
</template>

<script setup>
import { computed } from "vue";
import { useCartStore } from "@/stores/cart";

const props = defineProps({
  product: {
    type: Object,
    required: true,
  },
});

const cart = useCartStore();

const isInStock = computed(() => Number(props.product?.stock) > 0);

const stockLabel = computed(() =>
  isInStock.value ? `موجود (${props.product.stock})` : "ناموجود"
);

const addToCart = () => {
  if (!isInStock.value) {
    return;
  }
  cart.addToCart(props.product);
};

const formatPrice = (value) => {
  const price = Number(value);
  if (Number.isNaN(price)) {
    return "0.00";
  }
  return price.toFixed(2);
};
</script>
