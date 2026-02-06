<template>
  <section
    dir="rtl"
    lang="fa"
    class="min-h-screen bg-gradient-to-b from-white via-amber-50 to-rose-50"
  >
    <div class="mx-auto flex w-full max-w-md flex-col gap-6 px-6 py-16">
      <div>
        <h1 class="text-3xl font-semibold text-slate-900">ساخت حساب کاربری</h1>
        <p class="mt-2 text-sm text-slate-600">
          با ساخت حساب، پرداخت سریع‌تر و مدیریت سفارش‌ها را تجربه کنید.
        </p>
      </div>
      <div
        v-if="errorMessage"
        class="rounded-2xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700"
      >
        {{ errorMessage }}
      </div>
      <form
        class="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"
        @submit.prevent="handleRegister"
      >
        <label class="block text-xs font-semibold uppercase text-slate-500">
          نام کاربری
          <input
            v-model="username"
            type="text"
            required
            class="mt-2 w-full rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-700"
          />
        </label>
        <label class="mt-4 block text-xs font-semibold uppercase text-slate-500">
          ایمیل (اختیاری)
          <input
            v-model="email"
            type="email"
            class="mt-2 w-full rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-700"
          />
        </label>
        <label class="mt-4 block text-xs font-semibold uppercase text-slate-500">
          رمز عبور
          <input
            v-model="password"
            type="password"
            required
            class="mt-2 w-full rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-700"
          />
        </label>
        <button
          type="submit"
          class="mt-6 w-full rounded-lg bg-slate-900 px-4 py-2 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-60"
          :disabled="isSubmitting"
        >
          ساخت حساب
        </button>
      </form>
    </div>
  </section>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { useCartStore } from "@/stores/cart";

const cart = useCartStore();
const router = useRouter();

const username = ref("");
const email = ref("");
const password = ref("");
const errorMessage = ref("");
const isSubmitting = ref(false);

const parseRegisterError = (error) => {
  if (error?.response?.data) {
    const data = error.response.data;
    if (typeof data === "string") {
      return data;
    }
    if (data.detail) {
      return data.detail;
    }
  }
  return "ساخت حساب ناموفق بود.";
};

const handleRegister = async () => {
  errorMessage.value = "";
  isSubmitting.value = true;
  try {
    await cart.register({
      username: username.value,
      email: email.value,
      password: password.value,
    });
    router.push({ name: "login" });
  } catch (error) {
    errorMessage.value = parseRegisterError(error);
  } finally {
    isSubmitting.value = false;
  }
};
</script>
