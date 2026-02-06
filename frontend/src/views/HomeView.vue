<template>
  <section dir="rtl" lang="fa" class="relative min-h-screen overflow-hidden">
    <div
      class="pointer-events-none absolute -top-24 left-8 h-56 w-56 rounded-full bg-amber-200/40 blur-3xl animate-float-soft"
    ></div>
    <div
      class="pointer-events-none absolute top-24 right-0 h-72 w-72 rounded-full bg-emerald-200/40 blur-3xl animate-float-soft"
    ></div>
    <div class="mx-auto w-full max-w-6xl px-6 py-12">
      <div class="flex flex-col gap-8 md:flex-row md:items-end md:justify-between">
        <div class="max-w-2xl">
          <p class="text-xs font-semibold uppercase tracking-[0.2em] text-amber-700">
            کالکشن منتخب فصل
          </p>
          <h1 class="mt-3 text-3xl font-semibold text-slate-900 md:text-4xl">
            لباس‌هایی برای روزمره، رسمی و استایل شخصی شما
          </h1>
          <p class="mt-3 text-sm leading-7 text-slate-600">
            رنگ‌ها و سایزهای متنوع را ببینید، موجودی را چک کنید و اگر کالا موجود بود،
            با چند کلیک سبد خریدتان را کامل کنید.
          </p>
          <div class="mt-6 flex flex-wrap gap-3 text-xs text-slate-600">
            <span class="rounded-full bg-white/80 px-3 py-1 shadow-sm">ارسال سریع</span>
            <span class="rounded-full bg-white/80 px-3 py-1 shadow-sm">پیشنهادهای تازه</span>
            <span class="rounded-full bg-white/80 px-3 py-1 shadow-sm">پیگیری موجودی</span>
          </div>
        </div>
        <div class="grid w-full gap-3 sm:w-auto sm:grid-cols-2">
          <label class="text-xs font-semibold uppercase text-slate-500">
            دسته‌بندی
            <select
              v-model="selectedCategory"
              class="mt-2 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700 shadow-sm"
            >
              <option value="">همه</option>
              <option v-for="category in categories" :key="category.id" :value="category.id">
                {{ category.name }}
              </option>
            </select>
          </label>
          <label class="text-xs font-semibold uppercase text-slate-500">
            سایز
            <select
              v-model="selectedSize"
              class="mt-2 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700 shadow-sm"
            >
              <option value="">همه</option>
              <option v-for="size in sizes" :key="size" :value="size">
                {{ size }}
              </option>
            </select>
          </label>
        </div>
      </div>

      <div v-if="cart.filteredProducts.length" class="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        <ProductCard
          v-for="(product, index) in cart.filteredProducts"
          :key="product.id"
          :product="product"
          class="animate-fade-up"
          :style="{ animationDelay: `${index * 60}ms` }"
        />
      </div>
      <div v-else class="mt-12 rounded-2xl border border-dashed border-amber-200 bg-white/70 p-6 text-sm text-slate-600">
        محصولی با این فیلترها پیدا نشد. فیلترها را تغییر دهید.
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted } from "vue";
import ProductCard from "@/components/ProductCard.vue";
import { useCartStore } from "@/stores/cart";

const cart = useCartStore();

onMounted(() => {
  if (!cart.products.length) {
    cart.fetchProducts();
  }
});

const categories = computed(() => {
  const map = new Map();
  cart.products.forEach((product) => {
    if (product.category && !map.has(product.category)) {
      map.set(
        product.category,
        product.category_name || `دسته ${product.category}`
      );
    }
  });
  return Array.from(map, ([id, name]) => ({ id, name }));
});

const sizes = computed(() => {
  const set = new Set();
  cart.products.forEach((product) => {
    (product.variants || []).forEach((variant) => {
      if (variant.size) {
        set.add(variant.size);
      }
    });
  });
  return Array.from(set);
});

const selectedCategory = computed({
  get: () => (cart.filters.categoryId ? String(cart.filters.categoryId) : ""),
  set: (value) => {
    cart.setFilters({ categoryId: value ? Number(value) : null });
  },
});

const selectedSize = computed({
  get: () => cart.filters.size,
  set: (value) => {
    cart.setFilters({ size: value });
  },
});
</script>
