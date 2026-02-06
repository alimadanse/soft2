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
        v-if="!hasAvailableVariant"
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
            {{ priceLabel }} تومان
          </span>
          <span
            class="rounded-full px-3 py-1 text-[11px] font-semibold"
            :class="hasAvailableVariant ? 'bg-emerald-50 text-emerald-700' : 'bg-rose-50 text-rose-600'"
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
          سایز: {{ sizeLabel }}
        </span>
        <span class="rounded-full bg-white/80 px-2 py-1">
          رنگ: {{ colorLabel }}
        </span>
        <span class="rounded-full bg-white/80 px-2 py-1">
          موجودی: {{ totalStock }}
        </span>
      </div>
      <button
        class="mt-4 w-full rounded-lg bg-slate-900 px-4 py-2 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:bg-slate-300"
        :disabled="!hasAvailableVariant"
        @click="handleAction"
      >
        {{ actionLabel }}
      </button>
    </div>
  </article>
</template>

<script setup>
import { computed } from "vue";
import { useRouter } from "vue-router";
import { useCartStore } from "@/stores/cart";

const props = defineProps({
  product: {
    type: Object,
    required: true,
  },
});

const cart = useCartStore();
const router = useRouter();

const variants = computed(() => props.product?.variants || []);
const hasAvailableVariant = computed(() =>
  variants.value.some((variant) => Number(variant.stock) > 0)
);
const singleVariant = computed(() =>
  variants.value.length === 1 ? variants.value[0] : null
);

const totalStock = computed(() =>
  variants.value.reduce((sum, variant) => sum + Number(variant.stock || 0), 0)
);

const sizeLabel = computed(() => {
  const sizes = new Set(variants.value.map((variant) => variant.size));
  if (!sizes.size) {
    return "نامشخص";
  }
  return sizes.size > 2 ? "متنوع" : Array.from(sizes).join("، ");
});

const colorLabel = computed(() => {
  const colors = new Set(variants.value.map((variant) => variant.color));
  if (!colors.size) {
    return "نامشخص";
  }
  return colors.size > 2 ? "متنوع" : Array.from(colors).join("، ");
});

const priceLabel = computed(() => {
  if (!variants.value.length) {
    return formatPrice(props.product.price);
  }
  const prices = variants.value.map((variant) => Number(variant.price || 0));
  const minPrice = Math.min(...prices);
  const maxPrice = Math.max(...prices);
  if (minPrice === maxPrice) {
    return formatPrice(minPrice);
  }
  return `${formatPrice(minPrice)} تا ${formatPrice(maxPrice)}`;
});

const stockLabel = computed(() =>
  hasAvailableVariant.value ? "موجود" : "ناموجود"
);

const actionLabel = computed(() => {
  if (!hasAvailableVariant.value) {
    return "ناموجود";
  }
  if (singleVariant.value) {
    return "افزودن به سبد خرید";
  }
  return "انتخاب سایز و رنگ";
});

const handleAction = () => {
  if (!hasAvailableVariant.value) {
    return;
  }
  if (singleVariant.value) {
    cart.addToCart(props.product, singleVariant.value);
  } else {
    router.push({ name: "product-detail", params: { id: props.product.id } });
  }
};

const formatPrice = (value) => {
  const price = Number(value);
  if (Number.isNaN(price)) {
    return "0.00";
  }
  return price.toFixed(2);
};
</script>
