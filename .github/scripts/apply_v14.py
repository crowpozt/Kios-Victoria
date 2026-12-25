from pathlib import Path

project = Path("project")
candidates = list(project.glob("**/app/src/main/java/id/kiosvictoria/kasir/MainActivity.java"))
if len(candidates) != 1:
    raise SystemExit(f"Expected one MainActivity.java, found {len(candidates)}")
source = candidates[0]
code = source.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global code
    count = code.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one match, found {count}")
    code = code.replace(old, new, 1)

replace_once("t.setTextSize(size); t.setTextColor",
             't.setTextSize(size * (prefs==null?1f:prefs.getFloat("text_scale",1.28f))); t.setTextColor',
             "global text scaling")
replace_once('prefs==null?"Roboto":prefs.getString("font","Roboto")',
             'prefs==null?"Poppins":prefs.getString("font","Poppins")',
             "default font")
replace_once("b.setText(label); b.setAllCaps(false); b.setTextColor",
             'b.setText(label); b.setTextSize(16 * (prefs==null?1f:prefs.getFloat("text_scale",1.28f))); b.setAllCaps(false); b.setTextColor',
             "button text scaling")
replace_once("b.setAllCaps(false); b.setTextSize(11);",
             'b.setAllCaps(false); b.setTextSize(13 * prefs.getFloat("text_scale",1.28f));',
             "navigation text scaling")

options_old = '''        body.addView(text("Pilihan font",16,true));
        Spinner fonts=new Spinner(this); String[] choices={"Roboto","Poppins","Nunito","Montserrat","Lato"}; fonts.setAdapter(new ArrayAdapter<String>(this,android.R.layout.simple_spinner_dropdown_item,choices)); String saved=prefs.getString("font","Roboto"); for(int i=0;i<choices.length;i++)if(choices[i].equals(saved))fonts.setSelection(i); body.addView(fonts);
        body.addView(button("SIMPAN PENGATURAN",()->{darkMode=theme.getSelectedItemPosition()==1;prefs.edit().putBoolean("dark_mode",darkMode).putString("font",fonts.getSelectedItem().toString()).apply();msg("Pengaturan disimpan");showPage("Options");}));'''
options_new = '''        body.addView(text("Pilihan font",16,true));
        Spinner fonts=new Spinner(this); String[] choices={"Roboto","Poppins","Nunito","Montserrat","Lato"}; fonts.setAdapter(new ArrayAdapter<String>(this,android.R.layout.simple_spinner_dropdown_item,choices)); String saved=prefs.getString("font","Poppins"); for(int i=0;i<choices.length;i++)if(choices[i].equals(saved))fonts.setSelection(i); body.addView(fonts);
        body.addView(text("Ukuran huruf seluruh aplikasi",16,true));
        Spinner sizes=new Spinner(this); String[] sizeChoices={"Kecil","Normal","Besar"}; sizes.setAdapter(new ArrayAdapter<String>(this,android.R.layout.simple_spinner_dropdown_item,sizeChoices));
        float currentScale=prefs.getFloat("text_scale",1.28f); sizes.setSelection(currentScale<1.05f?0:currentScale<1.25f?1:2); body.addView(sizes);
        body.addView(button("SIMPAN PENGATURAN",()->{darkMode=theme.getSelectedItemPosition()==1;float[] scales={1.0f,1.12f,1.28f};prefs.edit().putBoolean("dark_mode",darkMode).putString("font",fonts.getSelectedItem().toString()).putFloat("text_scale",scales[sizes.getSelectedItemPosition()]).apply();msg("Pengaturan disimpan");showPage("Options");}));'''
replace_once(options_old, options_new, "font size settings")

replace_once("Pengaturan printer Bluetooth, akun pengguna, barcode kamera, dan pencadangan akan ditambahkan pada tahap berikutnya setelah diuji pada HP.",
             "Ukuran huruf dan pilihan font berlaku di seluruh aplikasi. Data dapat dicadangkan melalui menu Laporan.",
             "options help text")
replace_once("qtyInput=new EditText(this); qtyInput.setInputType(2);",
             'qtyInput=new EditText(this); qtyInput.setTextSize(22*prefs.getFloat("text_scale",1.28f)); qtyInput.setMinHeight(dp(58)); qtyInput.setInputType(2);',
             "quantity input")
replace_once("cashInput=new EditText(this); cashInput.setInputType(2);",
             'cashInput=new EditText(this); cashInput.setTextSize(20*prefs.getFloat("text_scale",1.28f)); cashInput.setMinHeight(dp(58)); cashInput.setInputType(2);',
             "cash input")
replace_once('EditText target=field("Nomor HP / ID pelanggan PLN",3); target.setTextSize(25);',
             'EditText target=field("Nomor HP / ID pelanggan PLN",3); target.setTextSize(25*prefs.getFloat("text_scale",1.28f));',
             "service target input")
replace_once("EditText field(String hint,int type){EditText e=new EditText(this);e.setHint(hint);e.setInputType(type);body.addView(e);return e;}",
             'EditText field(String hint,int type){EditText e=new EditText(this);e.setHint(hint);e.setInputType(type);e.setTextSize(18*prefs.getFloat("text_scale",1.28f));e.setMinHeight(dp(54));body.addView(e);return e;}',
             "form input scaling")

for var, hint in [('n','Nama barang'),('c','Harga modal'),('pr','Harga jual'),('st','Stok'),('code','Kode produk / barcode')]:
    old = f'EditText {var}=new EditText(this);{var}.setHint("{hint}")'
    new = f'EditText {var}=new EditText(this);{var}.setTextSize(18*prefs.getFloat("text_scale",1.28f));{var}.setHint("{hint}")'
    replace_once(old, new, f"{hint} edit field")
replace_once('EditText bulk=new EditText(this);bulk.setHint("Tempel atau ketik daftar produk di sini...")',
             'EditText bulk=new EditText(this);bulk.setTextSize(17*prefs.getFloat("text_scale",1.28f));bulk.setHint("Tempel atau ketik daftar produk di sini...")',
             "bulk entry scaling")

replace_once("    void msg(String s){Toast.makeText(this,s,Toast.LENGTH_LONG).show();}",
             '''    @Override public void onBackPressed(){
        new AlertDialog.Builder(this)
            .setTitle("Keluar dari Cashier Victoria?")
            .setMessage("Apakah Anda yakin ingin menutup aplikasi?")
            .setNegativeButton("BATAL",(dialog,which)->dialog.dismiss())
            .setPositiveButton("YA",(dialog,which)->finish())
            .show();
    }
    void msg(String s){Toast.makeText(this,s,Toast.LENGTH_LONG).show();}''',
             "exit confirmation")

source.write_text(code, encoding="utf-8")
gradle_file = source.parents[6] / "build.gradle.kts"
gradle = gradle_file.read_text(encoding="utf-8")
gradle = gradle.replace("versionCode = 5", "versionCode = 6").replace('versionName = "1.3"', 'versionName = "1.4"')
gradle_file.write_text(gradle, encoding="utf-8")
print("Applied Cashier Victoria v1.4 successfully.")
