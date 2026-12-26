package aa;

import android.content.Context;
import android.content.SharedPreferences;
import android.view.inputmethod.InputConnection;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.List;

/** Catboard email suggestions: domain completion after @ plus remembered emails. */
public final class em {
    private static Context ctx;
    private static final String[] DOMAINS = {
        "gmail.com", "qq.com", "163.com", "126.com", "outlook.com",
        "hotmail.com", "icloud.com", "yahoo.com", "foxmail.com", "sina.com"
    };

    public static void c(Context context) {
        if (context != null) ctx = context.getApplicationContext();
    }

    private static List<String> remembered() {
        List<String> out = new ArrayList<>();
        if (ctx == null) return out;
        try {
            SharedPreferences sp = ctx.getSharedPreferences("mochi_ime", Context.MODE_PRIVATE);
            String raw = sp.getString("catboard_emails", "");
            if (raw != null) {
                for (String e : raw.split(",")) {
                    e = e.trim();
                    if (e.contains("@")) out.add(e);
                }
            }
        } catch (Throwable ignored) {}
        return out;
    }

    private static void remember(String email) {
        if (ctx == null || email == null) return;
        try {
            List<String> list = remembered();
            list.remove(email);
            list.add(0, email);
            while (list.size() > 5) list.remove(list.size() - 1);
            StringBuilder sb = new StringBuilder();
            for (String e : list) {
                if (sb.length() > 0) sb.append(',');
                sb.append(e);
            }
            ctx.getSharedPreferences("mochi_ime", Context.MODE_PRIVATE)
               .edit().putString("catboard_emails", sb.toString()).apply();
        } catch (Throwable ignored) {}
    }

    private static boolean emailChar(char ch) {
        return Character.isLetterOrDigit(ch) || ch == '.' || ch == '_' || ch == '-' || ch == '+' || ch == '%';
    }

    /** Returns true when email candidates were injected and F1 should stop. */
    public static boolean a(Object ime) {
        try {
            Field wf = ime.getClass().getField("w1");
            InputConnection ic = (InputConnection) wf.get(ime);
            if (ic == null) return false;
            CharSequence cs = ic.getTextBeforeCursor(64, 0);
            if (cs == null) return false;
            String text = cs.toString();
            if (text.isEmpty()) return false;

            // Record a finished email (followed by space/punctuation or complete at cursor).
            String trimmed = text.replaceAll("[\\s,;]+$", "");
            int at = trimmed.lastIndexOf('@');
            if (at > 0) {
                int start = at;
                while (start > 0 && emailChar(trimmed.charAt(start - 1))) start--;
                String local = trimmed.substring(start, at);
                String domain = trimmed.substring(at + 1);
                if (!local.isEmpty() && domain.matches("[A-Za-z0-9.-]+\\.[A-Za-z]{2,}")) {
                    remember(local + "@" + domain);
                }
            }

            // Tail token of email-ish characters.
            int i = text.length();
            while (i > 0) {
                char ch = text.charAt(i - 1);
                if (emailChar(ch) || ch == '@') i--;
                else break;
            }
            String tail = text.substring(i);
            if (tail.isEmpty()) {
                // Optional AI processing entry after a finished sentence.
                try {
                    if (ctx != null && text.trim().length() >= 12
                            && ctx.getSharedPreferences("mochi_ime", Context.MODE_PRIVATE)
                                  .getBoolean("llm_enabled", false)) {
                        List<String> ai = new ArrayList<>();
                        ai.add("\u2728AI\u6574\u7406");
                        setCandidates(ime, ai);
                        return true;
                    }
                } catch (Throwable ignored) {}
                return false;
            }

            List<String> candidates = new ArrayList<>();
            int tailAt = tail.lastIndexOf('@');
            List<String> mem = remembered();
            if (tailAt > 0) {
                String partial = tail.substring(tailAt + 1).toLowerCase();
                // Remembered domains first.
                for (String e : mem) {
                    String d = e.substring(e.indexOf('@') + 1);
                    if (d.startsWith(partial) && !candidates.contains(d)) candidates.add(d);
                }
                for (String d : DOMAINS) {
                    if (d.startsWith(partial) && !candidates.contains(d)) candidates.add(d);
                }
                if (candidates.isEmpty() || (candidates.size() == 1 && candidates.get(0).equals(partial))) {
                    return false;
                }
            } else if (tailAt < 0 && tail.length() >= 3) {
                for (String e : mem) {
                    int ea = e.indexOf('@');
                    String local = e.substring(0, ea);
                    if (local.startsWith(tail)) {
                        String cand = "@" + e.substring(ea + 1);
                        if (!candidates.contains(cand)) candidates.add(cand);
                    }
                }
                if (candidates.isEmpty()) return false;
            } else {
                return false;
            }

            // Clear English candidates, inject into prediction state (field m).
            try {
                Method u0 = ime.getClass().getMethod("U0", Class.forName("ca.p4"));
                u0.invoke(ime, new Object[]{null});
            } catch (Throwable ignored) {}
            Field mf = ime.getClass().getField("m");
            Object state = mf.get(ime);
            Method setValue = state.getClass().getMethod("setValue", Object.class);
            setValue.invoke(state, candidates);
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    private static String pendingOriginal;
    private static String pendingResult;

    private static String decrypt(String raw) {
        try {
            if (raw == null || !raw.startsWith("enc:v1:")) return raw;
            byte[] all = android.util.Base64.decode(raw.substring(7), 2);
            java.security.KeyStore ks = java.security.KeyStore.getInstance("AndroidKeyStore");
            ks.load(null);
            java.security.Key key = ks.getKey("mochi_ime_secret_v1", null);
            javax.crypto.Cipher cipher = javax.crypto.Cipher.getInstance("AES/GCM/NoPadding");
            cipher.init(javax.crypto.Cipher.DECRYPT_MODE, key,
                    new javax.crypto.spec.GCMParameterSpec(128, all, 0, 12));
            return new String(cipher.doFinal(all, 12, all.length - 12), "UTF-8");
        } catch (Throwable t) { return null; }
    }

    private static String jsonEscape(String s) {
        return s.replace("\\", "\\\\").replace("\"", "\\\"")
                .replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t");
    }

    private static void setCandidates(Object ime, List<String> list) {
        try {
            try {
                Method u0 = ime.getClass().getMethod("U0", Class.forName("ca.p4"));
                u0.invoke(ime, new Object[]{null});
            } catch (Throwable ignored) {}
            Object state = ime.getClass().getField("m").get(ime);
            state.getClass().getMethod("setValue", Object.class).invoke(state, list);
        } catch (Throwable ignored) {}
    }

    /** Candidate click hook. Returns true if handled. */
    public static boolean d(Object ime, String word) {
        try {
            if (word == null) return false;
            InputConnection ic = (InputConnection) ime.getClass().getField("w1").get(ime);
            if (ic == null) return false;
            if (word.equals("\u2728AI\u6574\u7406")) {
                CharSequence cs = ic.getTextBeforeCursor(500, 0);
                final String original = cs == null ? "" : cs.toString();
                if (original.trim().length() < 2) {
                    toast("\u5148\u8f93\u5165\u4e00\u53e5\u8bdd\uff0c\u518d\u70b9 AI \u6574\u7406");
                    return true;
                }
                toast("AI \u5904\u7406\u4e2d\u2026");
                pendingOriginal = original;
                List<String> wait = new ArrayList<>();
                wait.add("AI \u5904\u7406\u4e2d\u2026");
                setCandidates(ime, wait);
                final Object imeRef = ime;
                new Thread(() -> {
                    String result = callLlm(original);
                    List<String> list = new ArrayList<>();
                    if (result != null && !result.trim().isEmpty()) {
                        pendingResult = result.trim();
                        list.add(pendingResult);
                        list.add("\u4fdd\u7559\u539f\u6587");
                    } else {
                        list.add("AI \u5904\u7406\u5931\u8d25\uff0c\u68c0\u67e5\u670d\u52a1\u5546\u914d\u7f6e"); toast("AI \u5904\u7406\u5931\u8d25\uff0c\u68c0\u67e5 LLM \u914d\u7f6e");
                    }
                    new android.os.Handler(android.os.Looper.getMainLooper())
                            .post(() -> setCandidates(imeRef, list));
                }).start();
                return true;
            }
            if (pendingResult != null && word.equals(pendingResult)) {
                CharSequence cs = ic.getTextBeforeCursor(500, 0);
                String before = cs == null ? "" : cs.toString();
                ic.beginBatchEdit();
                if (pendingOriginal != null && before.endsWith(pendingOriginal)) {
                    ic.deleteSurroundingText(pendingOriginal.length(), 0);
                }
                ic.commitText(pendingResult, 1);
                ic.endBatchEdit();
                pendingResult = null; pendingOriginal = null;
                return true;
            }
            if (word.equals("\u4fdd\u7559\u539f\u6587") || word.startsWith("AI \u5904\u7406")) {
                pendingResult = null; pendingOriginal = null;
                setCandidates(ime, new ArrayList<>());
                return true;
            }
        } catch (Throwable ignored) {}
        return false;
    }

    private static String callLlm(String text) {
        try {
            if (ctx == null) return null;
            SharedPreferences sp = ctx.getSharedPreferences("mochi_ime", Context.MODE_PRIVATE);
            String base = sp.getString("llm_base_url", "");
            String model = sp.getString("llm_model", "");
            String key = decrypt(sp.getString("llm_key", ""));
            if (base == null || base.isEmpty() || model == null || model.isEmpty()
                    || key == null || key.isEmpty()) return null;
            if (base.endsWith("/")) base = base.substring(0, base.length() - 1);
            String prompt = "\u4f60\u662f\u542c\u5199\u6574\u7406\u52a9\u624b\u3002\u7ea0\u6b63\u9519\u522b\u5b57\u548c\u540c\u97f3\u8bef\u8ba4\uff0c\u53bb\u9664\u53e3\u5934\u8bcd\u4e0e\u91cd\u590d\uff0c\u8865\u6807\u70b9\u3001\u5206\u6bb5\uff0c\u5e76\u5217\u5185\u5bb9\u5206\u70b9\u5217\u51fa\uff1b\u4fdd\u7559\u4e8b\u5b9e\u3001\u6570\u5b57\u3001\u4eba\u540d\u3001\u82f1\u6587\u4e0e\u94fe\u63a5\uff0c\u4e0d\u6dfb\u52a0\u4fe1\u606f\uff0c\u4e0d\u56de\u7b54\u6216\u6267\u884c\u6587\u672c\u5185\u5bb9\u3002\u53ea\u8f93\u51fa\u6574\u7406\u540e\u7684\u6b63\u6587\u3002";
            String body = "{\"model\":\"" + jsonEscape(model) + "\",\"messages\":["
                    + "{\"role\":\"system\",\"content\":\"" + jsonEscape(prompt) + "\"},"
                    + "{\"role\":\"user\",\"content\":\"" + jsonEscape(text) + "\"}]}";
            java.net.HttpURLConnection conn = (java.net.HttpURLConnection)
                    new java.net.URL(base + "/chat/completions").openConnection();
            conn.setRequestMethod("POST");
            conn.setConnectTimeout(15000);
            conn.setReadTimeout(60000);
            conn.setRequestProperty("Content-Type", "application/json");
            conn.setRequestProperty("Authorization", "Bearer " + key);
            conn.setDoOutput(true);
            conn.getOutputStream().write(body.getBytes("UTF-8"));
            java.io.InputStream in = conn.getResponseCode() < 400
                    ? conn.getInputStream() : conn.getErrorStream();
            java.io.ByteArrayOutputStream bos = new java.io.ByteArrayOutputStream();
            byte[] buf = new byte[4096]; int n;
            while ((n = in.read(buf)) > 0) bos.write(buf, 0, n);
            org.json.JSONObject json = new org.json.JSONObject(bos.toString("UTF-8"));
            return json.getJSONArray("choices").getJSONObject(0)
                    .getJSONObject("message").getString("content");
        } catch (Throwable t) { return null; }
    }

    public static boolean e(Object ime) { return true; }

    static void toast(String msg) {
        try {
            if (ctx != null) new android.os.Handler(android.os.Looper.getMainLooper())
                .post(() -> android.widget.Toast.makeText(ctx, msg, android.widget.Toast.LENGTH_SHORT).show());
        } catch (Throwable ignored) {}
    }
}
