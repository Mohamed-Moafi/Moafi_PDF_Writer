"""Bilingual Arabic (RTL) and English (LTR) localization system."""

from __future__ import annotations

from typing import Any

STRINGS: dict[str, dict[str, str]] = {
    "ar": {
        # App shell
        "app_title": "Moafi_PDF_Writer — أدوات PDF المحلية",
        "app_subtitle": "مجموعة أدوات احترافية لمعالجة ملفات PDF محلياً بالكامل بدون إنترنت",
        "offline_badge": "100% محلي — بدون إنترنت",
        "nav_home": "الرئيسية",
        "nav_back": "العودة للرئيسية",
        "nav_settings": "الإعدادات",
        "nav_about": "حول البرنامج",
        "nav_lang_toggle": "English",
        "nav_theme_dark": "داكن",
        "nav_theme_light": "فاتح",
        "home_hero_title": "مرحباً بك في Moafi_PDF_Writer",
        "home_hero_sub": "اسحب وأفلت ملفات PDF أو الصور في أي مكان داخل النافذة للبدء فوراً",
        "home_tools_heading": "الأدوات المتاحة (15 أداة محلية)",
        "home_recent_heading": "الملفات الأخيرة",
        "home_recent_empty": "لا توجد ملفات أخيرة بعد. افتح أو اسحب ملف PDF للبدء.",
        "home_clear_recent": "مسح السجل",
        "home_drop_choose_title": "اختر أداة للملفات المفلوتة",
        "home_drop_single_pdf": "تم إفلات ملف PDF: {name}. افتحه في:",
        "home_drop_multi_pdf": "تم إفلات {count} ملفات PDF. اختر الإجراء:",
        "home_open_info": "عرض المعلومات",
        "home_open_merge": "دمج الملفات",
        "home_open_batch": "المعالجة الجماعية",
        "home_open_unlock": "إزالة كلمة المرور",

        # Common controls
        "btn_browse_pdf": "اختيار ملف PDF",
        "btn_browse_pdfs": "اختيار ملفات PDF",
        "btn_browse_images": "اختيار صور",
        "btn_browse_image": "اختيار صورة",
        "btn_change_folder": "تغيير المجلد",
        "btn_reset_folder": "افتراضي (بجانب المصدر)",
        "btn_open_folder": "فتح مجلد الحفظ",
        "btn_open_file": "فتح الملف",
        "btn_cancel": "إلغاء",
        "btn_clear": "مسح",
        "btn_remove": "حذف",
        "btn_move_up": "أعلى",
        "btn_move_down": "أسفل",
        "btn_close": "إغلاق",
        "btn_save": "حفظ",
        "btn_prev": "السابق",
        "btn_next": "التالي",
        "btn_load_more": "تحميل المزيد من المصغرات",
        "btn_select_all": "تحديد الكل",
        "btn_deselect_all": "إلغاء التحديد",
        "btn_invert_selection": "عكس التحديد",
        "btn_run": "تنفيذ",
        "btn_refresh": "تحديث المعاينة",
        "btn_apply": "تطبيق",

        "lbl_output_folder": "مجلد الحفظ:",
        "lbl_output_default": "بجانب الملف الأصلي (لا يتم الكتابة فوق الأصل أبداً)",
        "lbl_drop_pdf_hint": "اسحب وأفلت ملف PDF هنا أو اضغط للاختيار",
        "lbl_drop_pdfs_hint": "اسحب وأفلت عدة ملفات PDF هنا أو اضغط للاضافة",
        "lbl_drop_images_hint": "اسحب وأفلت الصور (JPG / PNG) هنا أو اضغط للاضافة",
        "lbl_selected_file": "الملف المحدد:",
        "lbl_no_file": "لم يتم اختيار ملف بعد",
        "lbl_pages_count": "{count} صفحة",
        "lbl_files_count": "{count} ملف",
        "lbl_page_of": "صفحة {current} من {total}",
        "lbl_preview": "معاينة حية",
        "lbl_thumbnails": "مصغرات الصفحات",
        "lbl_ready": "جاهز",
        "lbl_processing": "جارٍ المعالجة...",
        "lbl_cancelled": "تم إلغاء العملية بأمان ولم يتم تعديل الملف الأصلي.",
        "lbl_success": "تمت العملية بنجاح!",
        "lbl_saved_to": "تم الحفظ في: {path}",
        "lbl_saved_multiple": "تم حفظ {count} ملفات في: {folder}",
        "lbl_drag_reorder_hint": "يمكنك سحب العناصر بالماوس لإعادة ترتيبها",
        "lbl_no_preview": "اختر ملف PDF لعرض المعاينة",
        "lbl_loading_thumbs": "جارٍ تحميل المصغرات...",
        "lbl_encrypted_badge": "محمي بكلمة مرور",
        "lbl_error_title": "تنبيه",
        "lbl_fix_hint": "الحل المقترح:",

        # File dialog titles
        "dlg_pick_pdf": "اختر ملف PDF",
        "dlg_pick_pdfs": "اختر ملفات PDF",
        "dlg_pick_images": "اختر صوراً",
        "dlg_pick_image": "اختر صورة",
        "dlg_pick_folder": "اختر مجلد الحفظ",
        "filetype_pdf": "ملفات PDF",
        "filetype_images": "ملفات الصور",
        "filetype_all": "كل الملفات",

        # Settings
        "settings_title": "إعدادات البرنامج",
        "settings_desc": "تُحفظ الإعدادات تلقائياً محلياً على جهازك.",
        "settings_lang_label": "لغة الواجهة والاتجاه:",
        "settings_lang_ar": "العربية (RTL — من اليمين لليسار)",
        "settings_lang_en": "English (LTR — Left to Right)",
        "settings_theme_label": "المظهر (كحلي وذهبي):",
        "settings_theme_light": "فاتح — أبيض وكحلي وذهبي",
        "settings_theme_dark": "داكن — كحلي ليلي وذهبي",
        "settings_output_label": "مجلد الحفظ الافتراضي:",
        "settings_output_note": "اتركه فارغاً لحفظ الملفات الناتجة بجانب الملف الأصلي دائماً.",
        "settings_recent_label": "سجل الملفات الأخيرة:",
        "settings_saved_msg": "تم حفظ الإعدادات بنجاح.",

        # About dialog
        "about_title": "حول Moafi_PDF_Writer",
        "about_version": "الإصدار {version}",
        "about_summary": "برنامج سطح مكتب متكامل باللغة العربية والإنجليزية لدمج، تقسيم، ضغط، تحرير، توقيع، وحماية ملفات PDF.",
        "about_privacy_title": "الخصوصية والأمان — معالجة محلية 100%",
        "about_privacy_body": (
            "تتم جميع عمليات المعالجة محلياً بنسبة 100% داخل جهازك.\n"
            "• لا يقوم البرنامج بأي اتصال بالإنترنت إطلاقاً.\n"
            "• لا يتم رفع أي ملف أو بيانات إلى أي خادم خارجي.\n"
            "• لا يحتوي البرنامج على أي تتبع أو تقارير أو اتصال تلقائي (Phone Home)."
        ),
        "about_tech": "المكتبات المستخدمة: PyMuPDF · pypdf · Pillow · Tkinter",
        "about_license": "Moafi_PDF_Writer — يعمل بدون تثبيت وبدون الحاجة لـ Python.",

        # Error messages
        "err_file_not_found": "تعذّر العثور على الملف:\n{detail}",
        "err_file_not_found_fix": "تأكد من وجود الملف وعدم نقله أو حذفه ثم أعد اختياره.",
        "err_corrupted_pdf": "الملف تالف أو ليس ملف PDF صالحاً:\n{detail}",
        "err_corrupted_pdf_fix": "جرّب فتح الملف في قارئ PDF آخر أو إعادة تصديره، ثم حاول مجدداً.",
        "err_password_required": "هذا الملف محمي بكلمة مرور ولا يمكن معالجته مباشرة:\n{detail}",
        "err_password_required_fix": "استخدم أداة «حماية وإزالة كلمة المرور» لإدخال كلمة المرور وإزالتها أولاً.",
        "err_invalid_password": "كلمة المرور المُدخلة غير صحيحة.\n{detail}",
        "err_invalid_password_fix": "تحقق من حالة الأحرف واللغة على لوحة المفاتيح وحاول مرة أخرى.",
        "err_invalid_page_range": "نطاق الصفحات غير صحيح:\n{detail}",
        "err_invalid_page_range_fix": "اكتب أرقام الصفحات مثل: 1-3, 5, 7-9 وتأكد أنها ضمن عدد صفحات الملف.",
        "err_permission_denied": "لا توجد صلاحية للوصول أو الكتابة في المسار:\n{detail}",
        "err_permission_denied_fix": "اختر مجلد حفظ آخر مثل المستندات أو سطح المكتب وتأكد أن الملف غير مفتوح في برنامج آخر.",
        "err_empty_input": "يرجى اختيار ملف واحد على الأقل أو تحديد صفحة واحدة قبل التنفيذ.",
        "err_empty_input_fix": "أضف الملفات المطلوبة أو حدد الصفحات ثم اضغط تنفيذ.",
        "err_unexpected": "حدث خطأ غير متوقع أثناء المعالجة:\n{detail}",
        "err_unexpected_fix": "تأكد من صلاحية الملف ومساحة القرص المتاحة ثم أعد المحاولة.",

        # Tool 1: Merge
        "tool_merge_title": "دمج ملفات PDF",
        "tool_merge_desc": "دمج عدة ملفات PDF في ملف واحد مع إعادة الترتيب بالسحب",
        "tool_merge_action": "دمج الملفات الآن",
        "tool_merge_output_name": "اسم الملف الناتج (اختياري):",
        "tool_merge_need_two": "يرجى إضافة ملفَي PDF على الأقل لإجراء الدمج.",

        # Tool 2: Split
        "tool_split_title": "تقسيم PDF",
        "tool_split_desc": "تقسيم حسب النطاقات، كل N صفحة، أو استخراج صفحات محددة",
        "tool_split_mode_ranges": "حسب نطاقات الصفحات (ملف لكل نطاق)",
        "tool_split_mode_every_n": "تقسيم كل N صفحة",
        "tool_split_mode_extract": "استخراج الصفحات المحددة في ملف واحد",
        "tool_split_ranges_label": "النطاقات (مثال: 1-3, 4-6, 8):",
        "tool_split_every_n_label": "عدد الصفحات في كل ملف:",
        "tool_split_extract_hint": "انقر على مصغرات الصفحات لتحديدها أو اكتب الأرقام مثل: 1, 3-5",
        "tool_split_action": "تنفيذ التقسيم",

        # Tool 3: Compress
        "tool_compress_title": "ضغط PDF",
        "tool_compress_desc": "تقليل حجم الملف بثلاث مستويات جودة مع مقارنة قبل وبعد",
        "tool_compress_level": "مستوى الجودة / الضغط:",
        "tool_compress_high": "جودة عالية (ضغط خفيف — مناسب للطباعة)",
        "tool_compress_medium": "متوازن (موصى به — جودة ممتازة وحجم أقل)",
        "tool_compress_low": "ضغط أقصى (أصغر حجم — مناسب للإرسال)",
        "tool_compress_action": "ضغط الملف",
        "tool_compress_before": "الحجم قبل الضغط:",
        "tool_compress_after": "الحجم بعد الضغط:",
        "tool_compress_saved": "تم توفير:",
        "tool_compress_already_opt": "الملف محسّن بالفعل ولا توجد صور كبيرة قابلة لضغط إضافي.",

        # Tool 4: Rotate
        "tool_rotate_title": "تدوير الصفحات",
        "tool_rotate_desc": "تدوير كل الصفحات أو صفحات مختارة بزوايا 90° أو 180° أو 270°",
        "tool_rotate_angle": "زاوية التدوير:",
        "tool_rotate_90": "90° مع عقارب الساعة",
        "tool_rotate_180": "180° (قلب الصفحة)",
        "tool_rotate_270": "270° (90° عكس عقارب الساعة)",
        "tool_rotate_scope": "الصفحات المستهدفة:",
        "tool_rotate_all": "كل الصفحات",
        "tool_rotate_selected": "صفحات محددة فقط",
        "tool_rotate_pages_label": "أرقام الصفحات (مثال: 1, 3-5):",
        "tool_rotate_action": "تدوير وحفظ",

        # Tool 5: Organize (Delete & Reorder)
        "tool_organize_title": "حذف وترتيب الصفحات",
        "tool_organize_desc": "إعادة ترتيب الصفحات بصرياً بالسحب وحذف الصفحات غير المطلوبة",
        "tool_organize_hint": "اسحب أي مصغر لتغيير مكانه، واضغط «حذف/استعادة» لإخفائه أو إعادته.",
        "tool_organize_delete_btn": "حذف / استعادة الصفحة المحددة",
        "tool_organize_reset_btn": "استعادة الترتيب الأصلي",
        "tool_organize_status": "صفحات محتفظ بها: {kept} | محذوفة: {deleted}",
        "tool_organize_action": "حفظ الترتيب الجديد",
        "tool_organize_deleted_tag": "محذوفة",

        # Tool 6: Page Numbers
        "tool_pagenums_title": "ترقيم الصفحات",
        "tool_pagenums_desc": "إضافة أرقام صفحات عربية أو إنجليزية بمواضع وتنسيقات متعددة",
        "tool_pagenums_position": "موضع الرقم:",
        "tool_pagenums_format": "تنسيق الرقم:",
        "tool_pagenums_start": "رقم البداية:",
        "tool_pagenums_size": "حجم الخط:",
        "tool_pagenums_color": "لون النص:",
        "tool_pagenums_action": "إضافة الأرقام وحفظ",
        "pos_bottom_center": "أسفل — وسط",
        "pos_bottom_right": "أسفل — يمين",
        "pos_bottom_left": "أسفل — يسار",
        "pos_top_center": "أعلى — وسط",
        "pos_top_right": "أعلى — يمين",
        "pos_top_left": "أعلى — يسار",
        "fmt_page_of_ar": "صفحة 1 من 5",
        "fmt_page_of_en": "Page 1 of 5",
        "fmt_slash": "1 / 5",
        "fmt_number": "1",
        "fmt_dash": "- 1 -",

        # Tool 7: Watermark
        "tool_watermark_title": "العلامة المائية",
        "tool_watermark_desc": "إضافة علامة مائية نصية (عربي/إنجليزي) أو صورة مع تحكم بالشفافية",
        "tool_wm_tab_text": "علامة مائية نصية",
        "tool_wm_tab_image": "علامة مائية صورة",
        "tool_wm_text_label": "نص العلامة المائية:",
        "tool_wm_text_default": "سري — نسخة داخلية",
        "tool_wm_font_size": "حجم الخط:",
        "tool_wm_opacity": "الشفافية ({val}%):",
        "tool_wm_angle": "زاوية الميل ({val}°):",
        "tool_wm_scale": "حجم الصورة ({val}%):",
        "tool_wm_color": "اللون:",
        "tool_wm_tiled": "تكرار العلامة على كامل الصفحة (شبكة)",
        "tool_wm_image_label": "ملف الصورة:",
        "tool_wm_action": "تطبيق العلامة المائية",

        # Tool 8: Security
        "tool_security_title": "كلمة المرور والحماية",
        "tool_security_desc": "تشفير الملف AES-256 مع صلاحيات أو إزالة كلمة المرور",
        "tool_sec_tab_protect": "حماية بكلمة مرور",
        "tool_sec_tab_unlock": "إزالة كلمة المرور",
        "tool_sec_user_pw": "كلمة مرور فتح الملف:",
        "tool_sec_owner_pw": "كلمة مرور الصلاحيات (اختياري):",
        "tool_sec_perm_heading": "الصلاحيات المسموحة:",
        "tool_sec_allow_print": "السماح بالطباعة",
        "tool_sec_allow_copy": "السماح بنسخ النصوص",
        "tool_sec_allow_modify": "السماح بالتعديل",
        "tool_sec_allow_annotate": "السماح بالتعليقات التوضيحية",
        "tool_sec_unlock_pw": "كلمة المرور الحالية:",
        "tool_sec_protect_action": "تشفير وحفظ",
        "tool_sec_unlock_action": "فك القفل وحفظ",
        "tool_sec_need_pw": "يرجى إدخال كلمة مرور واحدة على الأقل.",
        "tool_sec_not_encrypted": "هذا الملف غير محمي بكلمة مرور بالفعل.",

        # Tool 9: Extract Text
        "tool_extract_text_title": "استخراج النص",
        "tool_extract_text_desc": "استخراج النص إلى ملف TXT بترميز UTF-8 مع حفظ العربية بشكل سليم",
        "tool_ext_text_headers": "إضافة فاصل رقم الصفحة داخل الملف النصي",
        "tool_ext_text_action": "استخراج وحفظ TXT",
        "tool_ext_text_preview": "معاينة النص المستخرج:",
        "tool_ext_text_empty": "(لم يُعثر على نص قابل للاستخراج — قد يكون الملف ممسوحاً ضوئياً كصور)",

        # Tool 10: Extract Images
        "tool_extract_images_title": "استخراج الصور",
        "tool_extract_images_desc": "استخراج كل الصور المضمنة داخل PDF إلى مجلد مستقل",
        "tool_ext_img_min": "الحد الأدنى لأبعاد الصورة (بكسل):",
        "tool_ext_img_action": "استخراج الصور إلى مجلد",
        "tool_ext_img_count": "تم استخراج {count} صورة بنجاح.",
        "tool_ext_img_none": "لم يتم العثور على صور تطابق الحد الأدنى داخل هذا الملف.",

        # Tool 11: Images to PDF
        "tool_img2pdf_title": "تحويل الصور إلى PDF",
        "tool_img2pdf_desc": "دمج صور JPG وPNG متعددة في ملف PDF واحد",
        "tool_img2pdf_page_size": "حجم الصفحة:",
        "tool_img2pdf_fit": "مطابقة حجم الصورة",
        "tool_img2pdf_a4": "A4",
        "tool_img2pdf_letter": "Letter",
        "tool_img2pdf_orient": "الاتجاه:",
        "tool_img2pdf_auto": "تلقائي",
        "tool_img2pdf_portrait": "عمودي",
        "tool_img2pdf_landscape": "أفقي",
        "tool_img2pdf_action": "إنشاء ملف PDF",

        # Tool 12: PDF to Images
        "tool_pdf2img_title": "تحويل PDF إلى صور",
        "tool_pdf2img_desc": "تصدير صفحات PDF إلى صور PNG أو JPG بدقة DPI قابلة للاختيار",
        "tool_pdf2img_format": "صيغة الصور:",
        "tool_pdf2img_dpi": "الدقة (DPI):",
        "tool_pdf2img_pages": "الصفحات (فارغ = كل الصفحات):",
        "tool_pdf2img_action": "تحويل إلى صور",

        # Tool 13: Sign PDF
        "tool_sign_title": "توقيع PDF",
        "tool_sign_desc": "إضافة صورة توقيع أو اسم مكتوب في الصفحة والموضع المطلوبين",
        "tool_sign_mode_text": "توقيع نصي (الاسم)",
        "tool_sign_mode_image": "صورة توقيع (PNG / JPG)",
        "tool_sign_name_label": "الاسم / نص التوقيع:",
        "tool_sign_include_date": "إضافة تاريخ اليوم أسفل التوقيع",
        "tool_sign_page_label": "رقم الصفحة:",
        "tool_sign_x_label": "الموضع الأفقي ({val}%):",
        "tool_sign_y_label": "الموضع العمودي ({val}%):",
        "tool_sign_width_label": "حجم التوقيع ({val}%):",
        "tool_sign_font_size": "حجم خط التوقيع:",
        "tool_sign_click_hint": "انقر مباشرة على معاينة الصفحة لتحديد مكان التوقيع",
        "tool_sign_action": "إدراج التوقيع وحفظ",

        # Tool 14: PDF Info & Metadata Editor
        "tool_info_title": "معلومات وبيانات PDF",
        "tool_info_desc": "عرض عدد الصفحات والحجم والبيانات الوصفية وتعديل العنوان والمؤلف",
        "tool_info_pages": "عدد الصفحات",
        "tool_info_size": "حجم الملف",
        "tool_info_version": "إصدار PDF",
        "tool_info_dims": "أبعاد الصفحة الأولى",
        "tool_info_encrypted": "الحماية",
        "tool_info_yes": "نعم (محمي)",
        "tool_info_no": "لا (غير محمي)",
        "tool_info_creator": "المنشئ (Creator)",
        "tool_info_producer": "المنتج (Producer)",
        "tool_info_created": "تاريخ الإنشاء",
        "tool_info_modified": "تاريخ التعديل",
        "tool_info_edit_heading": "تعديل البيانات الوصفية (حفظ كملف جديد)",
        "tool_info_meta_title": "العنوان (Title):",
        "tool_info_meta_author": "المؤلف (Author):",
        "tool_info_meta_subject": "الموضوع (Subject):",
        "tool_info_meta_keywords": "الكلمات المفتاحية:",
        "tool_info_save_action": "حفظ البيانات في ملف جديد",

        # Tool 15: Batch Mode
        "tool_batch_title": "المعالجة الجماعية",
        "tool_batch_desc": "تطبيق الضغط أو التدوير أو العلامة المائية على عدة ملفات دفعة واحدة",
        "tool_batch_op_label": "العملية الجماعية:",
        "tool_batch_op_compress": "ضغط الملفات",
        "tool_batch_op_rotate": "تدوير الملفات",
        "tool_batch_op_wm_text": "علامة مائية نصية",
        "tool_batch_op_wm_image": "علامة مائية صورة",
        "tool_batch_action": "بدء المعالجة الجماعية",
        "tool_batch_results": "نتائج المعالجة:",
        "tool_batch_summary": "نجح: {ok} | فشل: {failed} من أصل {total}",
        "tool_batch_need_folder": "يرجى اختيار مجلد لحفظ نتائج المعالجة الجماعية.",
    },
    "en": {
        # App shell
        "app_title": "Moafi_PDF_Writer — Offline PDF Toolkit",
        "app_subtitle": "Professional desktop toolkit for 100% local, offline PDF processing",
        "offline_badge": "100% Local — Offline",
        "nav_home": "Home",
        "nav_back": "Back to Home",
        "nav_settings": "Settings",
        "nav_about": "About",
        "nav_lang_toggle": "العربية",
        "nav_theme_dark": "Dark",
        "nav_theme_light": "Light",
        "home_hero_title": "Welcome to Moafi_PDF_Writer",
        "home_hero_sub": "Drag and drop PDFs or images anywhere onto the window to get started",
        "home_tools_heading": "Available Tools (15 Offline Tools)",
        "home_recent_heading": "Recent Files",
        "home_recent_empty": "No recent files yet. Open or drop a PDF file to get started.",
        "home_clear_recent": "Clear History",
        "home_drop_choose_title": "Choose a tool for dropped files",
        "home_drop_single_pdf": "Dropped PDF: {name}. Open in:",
        "home_drop_multi_pdf": "Dropped {count} PDF files. Choose an action:",
        "home_open_info": "View Info",
        "home_open_merge": "Merge Files",
        "home_open_batch": "Batch Mode",
        "home_open_unlock": "Unlock PDF",

        # Common controls
        "btn_browse_pdf": "Choose PDF File",
        "btn_browse_pdfs": "Choose PDF Files",
        "btn_browse_images": "Choose Images",
        "btn_browse_image": "Choose Image",
        "btn_change_folder": "Change Folder",
        "btn_reset_folder": "Default (Next to Source)",
        "btn_open_folder": "Open Output Folder",
        "btn_open_file": "Open File",
        "btn_cancel": "Cancel",
        "btn_clear": "Clear",
        "btn_remove": "Remove",
        "btn_move_up": "Up",
        "btn_move_down": "Down",
        "btn_close": "Close",
        "btn_save": "Save",
        "btn_prev": "Previous",
        "btn_next": "Next",
        "btn_load_more": "Load More Thumbnails",
        "btn_select_all": "Select All",
        "btn_deselect_all": "Deselect All",
        "btn_invert_selection": "Invert Selection",
        "btn_run": "Run",
        "btn_refresh": "Refresh Preview",
        "btn_apply": "Apply",

        "lbl_output_folder": "Output Folder:",
        "lbl_output_default": "Next to source file (original is never overwritten)",
        "lbl_drop_pdf_hint": "Drag & drop a PDF file here or click to browse",
        "lbl_drop_pdfs_hint": "Drag & drop multiple PDF files here or click to add",
        "lbl_drop_images_hint": "Drag & drop images (JPG / PNG) here or click to add",
        "lbl_selected_file": "Selected File:",
        "lbl_no_file": "No file selected yet",
        "lbl_pages_count": "{count} pages",
        "lbl_files_count": "{count} files",
        "lbl_page_of": "Page {current} of {total}",
        "lbl_preview": "Live Preview",
        "lbl_thumbnails": "Page Thumbnails",
        "lbl_ready": "Ready",
        "lbl_processing": "Processing...",
        "lbl_cancelled": "Operation cancelled safely. Original file was not modified.",
        "lbl_success": "Completed successfully!",
        "lbl_saved_to": "Saved to: {path}",
        "lbl_saved_multiple": "Saved {count} files to: {folder}",
        "lbl_drag_reorder_hint": "Drag items with the mouse to reorder them",
        "lbl_no_preview": "Select a PDF file to view preview",
        "lbl_loading_thumbs": "Loading thumbnails...",
        "lbl_encrypted_badge": "Password Protected",
        "lbl_error_title": "Notice",
        "lbl_fix_hint": "Suggested Fix:",

        # File dialog titles
        "dlg_pick_pdf": "Select PDF File",
        "dlg_pick_pdfs": "Select PDF Files",
        "dlg_pick_images": "Select Images",
        "dlg_pick_image": "Select Image",
        "dlg_pick_folder": "Select Output Folder",
        "filetype_pdf": "PDF Files",
        "filetype_images": "Image Files",
        "filetype_all": "All Files",

        # Settings
        "settings_title": "Application Settings",
        "settings_desc": "Settings are saved locally on your computer.",
        "settings_lang_label": "Interface Language & Direction:",
        "settings_lang_ar": "العربية (RTL — Right to Left)",
        "settings_lang_en": "English (LTR — Left to Right)",
        "settings_theme_label": "Color Theme (Navy & Gold):",
        "settings_theme_light": "Light — White, Navy & Gold",
        "settings_theme_dark": "Dark — Midnight Navy & Gold",
        "settings_output_label": "Default Output Folder:",
        "settings_output_note": "Leave blank to save output files next to each source file.",
        "settings_recent_label": "Recent Files History:",
        "settings_saved_msg": "Settings saved successfully.",

        # About dialog
        "about_title": "About Moafi_PDF_Writer",
        "about_version": "Version {version}",
        "about_summary": "A complete offline Arabic & English desktop toolkit to merge, split, compress, edit, sign, and protect PDF files.",
        "about_privacy_title": "Privacy & Security — 100% Local Processing",
        "about_privacy_body": (
            "All PDF processing runs 100% locally on your device.\n"
            "• Never makes any network or internet connection.\n"
            "• Never uploads files or data to any external server.\n"
            "• Zero telemetry, analytics, or phone-home behavior."
        ),
        "about_tech": "Built with: PyMuPDF · pypdf · Pillow · Tkinter",
        "about_license": "Moafi_PDF_Writer — Standalone, no installation and no Python required.",

        # Error messages
        "err_file_not_found": "File could not be found:\n{detail}",
        "err_file_not_found_fix": "Verify that the file exists and has not been moved or deleted, then select it again.",
        "err_corrupted_pdf": "The file is corrupted or not a valid PDF:\n{detail}",
        "err_corrupted_pdf_fix": "Try opening it in another PDF reader or re-exporting it, then try again.",
        "err_password_required": "This PDF is password-protected and cannot be processed directly:\n{detail}",
        "err_password_required_fix": "Open the \"Password & Protection\" tool to unlock it with the password first.",
        "err_invalid_password": "The password you entered is incorrect.\n{detail}",
        "err_invalid_password_fix": "Check Caps Lock and keyboard layout, then try again.",
        "err_invalid_page_range": "Invalid page range:\n{detail}",
        "err_invalid_page_range_fix": "Use 1-based ranges such as 1-3, 5, 7-9 within the document's page count.",
        "err_permission_denied": "Permission denied when accessing or writing:\n{detail}",
        "err_permission_denied_fix": "Choose another output folder (e.g., Documents or Desktop) and ensure the file is not open elsewhere.",
        "err_empty_input": "Please select at least one file or page before running.",
        "err_empty_input_fix": "Add the required files or select pages, then click Run.",
        "err_unexpected": "An unexpected error occurred:\n{detail}",
        "err_unexpected_fix": "Verify the file integrity and available disk space, then try again.",

        # Tool 1: Merge
        "tool_merge_title": "Merge PDFs",
        "tool_merge_desc": "Combine multiple PDFs into one with drag-to-reorder",
        "tool_merge_action": "Merge Files Now",
        "tool_merge_output_name": "Output file name (optional):",
        "tool_merge_need_two": "Please add at least two PDF files to merge.",

        # Tool 2: Split
        "tool_split_title": "Split PDF",
        "tool_split_desc": "Split by page ranges, every N pages, or extract selected pages",
        "tool_split_mode_ranges": "By page ranges (one file per range)",
        "tool_split_mode_every_n": "Split every N pages",
        "tool_split_mode_extract": "Extract selected pages into one PDF",
        "tool_split_ranges_label": "Ranges (e.g., 1-3, 4-6, 8):",
        "tool_split_every_n_label": "Pages per output file:",
        "tool_split_extract_hint": "Click page thumbnails to select or type numbers like 1, 3-5",
        "tool_split_action": "Split PDF",

        # Tool 3: Compress
        "tool_compress_title": "Compress PDF",
        "tool_compress_desc": "Shrink file size with 3 quality levels and before/after stats",
        "tool_compress_level": "Quality / Compression Level:",
        "tool_compress_high": "High Quality (Light compression — print ready)",
        "tool_compress_medium": "Balanced (Recommended — great quality, smaller size)",
        "tool_compress_low": "Max Compression (Smallest size — easy sharing)",
        "tool_compress_action": "Compress File",
        "tool_compress_before": "Size Before:",
        "tool_compress_after": "Size After:",
        "tool_compress_saved": "Saved:",
        "tool_compress_already_opt": "File is already well-optimized with no large compressible images.",

        # Tool 4: Rotate
        "tool_rotate_title": "Rotate Pages",
        "tool_rotate_desc": "Rotate all or selected pages by 90°, 180°, or 270°",
        "tool_rotate_angle": "Rotation Angle:",
        "tool_rotate_90": "90° Clockwise",
        "tool_rotate_180": "180° (Flip upside down)",
        "tool_rotate_270": "270° (90° Counter-clockwise)",
        "tool_rotate_scope": "Target Pages:",
        "tool_rotate_all": "All Pages",
        "tool_rotate_selected": "Selected Pages Only",
        "tool_rotate_pages_label": "Page numbers (e.g., 1, 3-5):",
        "tool_rotate_action": "Rotate & Save",

        # Tool 5: Organize
        "tool_organize_title": "Delete & Reorder",
        "tool_organize_desc": "Visually drag to reorder pages and remove unwanted ones",
        "tool_organize_hint": "Drag thumbnails to reorder. Click Delete/Restore to toggle removal.",
        "tool_organize_delete_btn": "Delete / Restore Selected Page",
        "tool_organize_reset_btn": "Reset Original Order",
        "tool_organize_status": "Kept pages: {kept} | Deleted: {deleted}",
        "tool_organize_action": "Save New Order",
        "tool_organize_deleted_tag": "Deleted",

        # Tool 6: Page Numbers
        "tool_pagenums_title": "Page Numbers",
        "tool_pagenums_desc": "Add Arabic or English page numbers with position & format options",
        "tool_pagenums_position": "Position:",
        "tool_pagenums_format": "Format:",
        "tool_pagenums_start": "Start Number:",
        "tool_pagenums_size": "Font Size:",
        "tool_pagenums_color": "Text Color:",
        "tool_pagenums_action": "Add Numbers & Save",
        "pos_bottom_center": "Bottom — Center",
        "pos_bottom_right": "Bottom — Right",
        "pos_bottom_left": "Bottom — Left",
        "pos_top_center": "Top — Center",
        "pos_top_right": "Top — Right",
        "pos_top_left": "Top — Left",
        "fmt_page_of_ar": "صفحة 1 من 5",
        "fmt_page_of_en": "Page 1 of 5",
        "fmt_slash": "1 / 5",
        "fmt_number": "1",
        "fmt_dash": "- 1 -",

        # Tool 7: Watermark
        "tool_watermark_title": "Watermark",
        "tool_watermark_desc": "Add Arabic/English text or image watermark with opacity control",
        "tool_wm_tab_text": "Text Watermark",
        "tool_wm_tab_image": "Image Watermark",
        "tool_wm_text_label": "Watermark Text:",
        "tool_wm_text_default": "CONFIDENTIAL",
        "tool_wm_font_size": "Font Size:",
        "tool_wm_opacity": "Opacity ({val}%):",
        "tool_wm_angle": "Angle ({val}°):",
        "tool_wm_scale": "Image Scale ({val}%):",
        "tool_wm_color": "Color:",
        "tool_wm_tiled": "Tile watermark across the full page",
        "tool_wm_image_label": "Image File:",
        "tool_wm_action": "Apply Watermark",

        # Tool 8: Security
        "tool_security_title": "Password & Protect",
        "tool_security_desc": "Encrypt with AES-256 permissions or remove an existing password",
        "tool_sec_tab_protect": "Protect with Password",
        "tool_sec_tab_unlock": "Remove Password",
        "tool_sec_user_pw": "Open Password:",
        "tool_sec_owner_pw": "Owner / Permissions Password (optional):",
        "tool_sec_perm_heading": "Allowed Permissions:",
        "tool_sec_allow_print": "Allow Printing",
        "tool_sec_allow_copy": "Allow Copying Text",
        "tool_sec_allow_modify": "Allow Modifying",
        "tool_sec_allow_annotate": "Allow Annotations",
        "tool_sec_unlock_pw": "Current Password:",
        "tool_sec_protect_action": "Encrypt & Save",
        "tool_sec_unlock_action": "Unlock & Save",
        "tool_sec_need_pw": "Please enter at least one password.",
        "tool_sec_not_encrypted": "This PDF is already unlocked (not password-protected).",

        # Tool 9: Extract Text
        "tool_extract_text_title": "Extract Text",
        "tool_extract_text_desc": "Export UTF-8 TXT file preserving Arabic text accurately",
        "tool_ext_text_headers": "Include page header separators in output file",
        "tool_ext_text_action": "Extract & Save TXT",
        "tool_ext_text_preview": "Extracted Text Preview:",
        "tool_ext_text_empty": "(No extractable text found — document may contain scanned images)",

        # Tool 10: Extract Images
        "tool_extract_images_title": "Extract Images",
        "tool_extract_images_desc": "Export all embedded images from a PDF into a folder",
        "tool_ext_img_min": "Minimum image dimension (px):",
        "tool_ext_img_action": "Extract Images to Folder",
        "tool_ext_img_count": "Successfully extracted {count} images.",
        "tool_ext_img_none": "No images meeting the minimum size were found in this PDF.",

        # Tool 11: Images to PDF
        "tool_img2pdf_title": "Images to PDF",
        "tool_img2pdf_desc": "Combine multiple JPG and PNG images into a single PDF",
        "tool_img2pdf_page_size": "Page Size:",
        "tool_img2pdf_fit": "Fit to Image Size",
        "tool_img2pdf_a4": "A4",
        "tool_img2pdf_letter": "Letter",
        "tool_img2pdf_orient": "Orientation:",
        "tool_img2pdf_auto": "Auto",
        "tool_img2pdf_portrait": "Portrait",
        "tool_img2pdf_landscape": "Landscape",
        "tool_img2pdf_action": "Create PDF",

        # Tool 12: PDF to Images
        "tool_pdf2img_title": "PDF to Images",
        "tool_pdf2img_desc": "Render PDF pages as PNG or JPG images at selectable DPI",
        "tool_pdf2img_format": "Image Format:",
        "tool_pdf2img_dpi": "Resolution (DPI):",
        "tool_pdf2img_pages": "Pages (blank = all pages):",
        "tool_pdf2img_action": "Convert to Images",

        # Tool 13: Sign PDF
        "tool_sign_title": "Sign PDF",
        "tool_sign_desc": "Place a signature image or typed name on any page & position",
        "tool_sign_mode_text": "Typed Signature (Name)",
        "tool_sign_mode_image": "Signature Image (PNG / JPG)",
        "tool_sign_name_label": "Signer Name / Text:",
        "tool_sign_include_date": "Include today's date under signature",
        "tool_sign_page_label": "Page Number:",
        "tool_sign_x_label": "Horizontal Position ({val}%):",
        "tool_sign_y_label": "Vertical Position ({val}%):",
        "tool_sign_width_label": "Signature Width ({val}%):",
        "tool_sign_font_size": "Signature Font Size:",
        "tool_sign_click_hint": "Click directly on the page preview to pick placement",
        "tool_sign_action": "Place Signature & Save",

        # Tool 14: PDF Info & Metadata Editor
        "tool_info_title": "PDF Info & Metadata",
        "tool_info_desc": "View page count, size, metadata, and edit title/author",
        "tool_info_pages": "Page Count",
        "tool_info_size": "File Size",
        "tool_info_version": "PDF Version",
        "tool_info_dims": "First Page Size",
        "tool_info_encrypted": "Encrypted",
        "tool_info_yes": "Yes (Protected)",
        "tool_info_no": "No (Unlocked)",
        "tool_info_creator": "Creator",
        "tool_info_producer": "Producer",
        "tool_info_created": "Created",
        "tool_info_modified": "Modified",
        "tool_info_edit_heading": "Edit Metadata (saves as new file)",
        "tool_info_meta_title": "Title:",
        "tool_info_meta_author": "Author:",
        "tool_info_meta_subject": "Subject:",
        "tool_info_meta_keywords": "Keywords:",
        "tool_info_save_action": "Save Metadata to New File",

        # Tool 15: Batch Mode
        "tool_batch_title": "Batch Mode",
        "tool_batch_desc": "Apply compress, rotate, or watermark to many files at once",
        "tool_batch_op_label": "Batch Operation:",
        "tool_batch_op_compress": "Compress Files",
        "tool_batch_op_rotate": "Rotate Files",
        "tool_batch_op_wm_text": "Text Watermark",
        "tool_batch_op_wm_image": "Image Watermark",
        "tool_batch_action": "Start Batch Processing",
        "tool_batch_results": "Processing Results:",
        "tool_batch_summary": "Succeeded: {ok} | Failed: {failed} of {total}",
        "tool_batch_need_folder": "Please select an output folder for batch results.",
    },
}


class Translator:
    """Provides localized strings and RTL/LTR layout helpers."""

    def __init__(self, language: str = "ar") -> None:
        self.language = language if language in STRINGS else "ar"

    def set_language(self, language: str) -> None:
        self.language = language if language in STRINGS else "ar"

    @property
    def is_rtl(self) -> bool:
        return self.language == "ar"

    def t(self, key: str, **kwargs: Any) -> str:
        table = STRINGS.get(self.language, STRINGS["ar"])
        text = table.get(key, STRINGS["en"].get(key, key))
        if kwargs:
            try:
                return text.format(**kwargs)
            except (KeyError, ValueError):
                return text
        return text

    def anchor(self) -> str:
        return "e" if self.is_rtl else "w"

    def justify(self) -> str:
        return "right" if self.is_rtl else "left"

    def side_start(self) -> str:
        return "right" if self.is_rtl else "left"

    def side_end(self) -> str:
        return "left" if self.is_rtl else "right"

    def format_friendly_error(self, exc: BaseException) -> tuple[str, str]:
        """Return (message, suggested_fix) in the current UI language."""
        code = getattr(exc, "error_code", "unexpected")
        detail = str(exc) or exc.__class__.__name__
        msg_key = f"err_{code}"
        fix_key = f"err_{code}_fix"
        if msg_key not in STRINGS[self.language]:
            msg_key = "err_unexpected"
            fix_key = "err_unexpected_fix"
        return self.t(msg_key, detail=detail), self.t(fix_key)
