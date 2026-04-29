#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_log.h"
#include "bsp/esp-bsp.h"
#include "driver/uart.h"
#include "esp_rom_sys.h"
#include <math.h>
#include <stdlib.h>

static const char *TAG = "omer_mb";

/* 
 * DMX Configuration 
 */
#define DMX_TX_PIN      (19) // Connected to TXD of XY-017
#define DMX_RX_PIN      (20) // Connected to RXD of XY-017

#define DMX_UART_NUM    UART_NUM_1
#define DMX_BAUD_RATE   250000
#define DMX_DATA_LEN    513 // Supports 512 channels

// Global DMX state array (shared between LVGL and DMX task)
static uint8_t dmx_data[DMX_DATA_LEN] = {0};
static portMUX_TYPE dmx_spinlock = portMUX_INITIALIZER_UNLOCKED;

// --- UI State & Variables ---
static lv_obj_t * scr_idle;
static lv_obj_t * scr_config;
static lv_obj_t * sliders[7]; // Index 1-6 for the 6 sliders on screen
static lv_obj_t * val_labels[7];
static int current_spot = 1; // 1 = CH1-6, 2 = CH7-12
static bool party_mode = false;
static uint32_t last_activity_time = 0;

void update_sliders_from_dmx(void);

// Helper to track user input for the screensaver timeout
static void update_activity(void) {
    last_activity_time = lv_tick_get();
}

static void screen_pressed_cb(lv_event_t * e) {
    update_activity();
}

/* 
 * --- DMX Hardware Task --- 
 * Uses the XY-017 Auto-Flow critical-section workaround
 */
void dmx_init(void)
{
    uart_config_t uart_config = {
        .baud_rate = DMX_BAUD_RATE,
        .data_bits = UART_DATA_8_BITS,
        .parity    = UART_PARITY_DISABLE,
        .stop_bits = UART_STOP_BITS_2,
        .flow_ctrl = UART_HW_FLOWCTRL_DISABLE,
        .source_clk = UART_SCLK_DEFAULT,
    };
    ESP_ERROR_CHECK(uart_param_config(DMX_UART_NUM, &uart_config));
    ESP_ERROR_CHECK(uart_set_pin(DMX_UART_NUM, DMX_TX_PIN, DMX_RX_PIN, UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE));
    ESP_ERROR_CHECK(uart_driver_install(DMX_UART_NUM, DMX_DATA_LEN * 2, 0, 0, NULL, 0));
    ESP_LOGI(TAG, "DMX initialized for Multi-Device");
}

void dmx_send_frame(void)
{
    uart_wait_tx_done(DMX_UART_NUM, portMAX_DELAY);
    esp_rom_delay_us(100);

    portENTER_CRITICAL(&dmx_spinlock);
    uart_set_line_inverse(DMX_UART_NUM, UART_SIGNAL_TXD_INV);
    esp_rom_delay_us(180); // 180 us Break
    
    uart_set_line_inverse(DMX_UART_NUM, 0);
    esp_rom_delay_us(12); // Exactly 12us MAB!
    
    // Inject first byte to lock XY-017 into TX mode seamlessly
    uart_tx_chars(DMX_UART_NUM, (const char *)dmx_data, 1);
    portEXIT_CRITICAL(&dmx_spinlock);

    uart_write_bytes(DMX_UART_NUM, (const char *)dmx_data + 1, DMX_DATA_LEN - 1);
}

void dmx_task(void *pvParameters)
{
    dmx_init();
    dmx_data[0] = 0;

    while (1) {
        dmx_send_frame();
        vTaskDelay(pdMS_TO_TICKS(40)); // 25Hz refresh rate for hardware stability
    }
}

/* 
 * --- Automation & Timers --- 
 */
static void inactivity_timer_cb(lv_timer_t * timer) {
    if ((lv_tick_get() - last_activity_time) > 5000 && lv_screen_active() == scr_config) {
        lv_screen_load(scr_idle); // Switch to Screensaver
    }
}

static void party_mode_timer_cb(lv_timer_t * timer) {
    if (!party_mode) return;

    uint32_t t = lv_tick_get();
    
    // Generate smooth, perfectly synced sine-wave oscillations
    // Time multiplier controls speed (0.002 is medium-fast)
    uint8_t red_val   = (uint8_t)((sin(t * 0.002) * 127) + 128);
    uint8_t green_val = (uint8_t)((sin(t * 0.002 + 2.0) * 127) + 128); // Phase shifted
    uint8_t blue_val  = (uint8_t)((sin(t * 0.002 + 4.0) * 127) + 128); // Phase shifted
    
    // Apply automation to Spot 1 (CH 1-6)
    dmx_data[1] = 255; // Keep mode manual so RGB works
    dmx_data[2] = red_val;
    dmx_data[3] = green_val;
    dmx_data[4] = blue_val;
    dmx_data[5] = 0;   // Keep white off for vivid colors
    dmx_data[6] = 0;   // Keep FX off

    // Apply automation to Spot 2 (CH 7-12)
    // We invert the colors so the spots look dynamic together!
    dmx_data[7]  = 255; 
    dmx_data[8]  = blue_val;  // Spot 2 Red gets Spot 1 Blue
    dmx_data[9]  = red_val;   // Spot 2 Green gets Spot 1 Red
    dmx_data[10] = green_val; // Spot 2 Blue gets Spot 1 Green
    dmx_data[11] = 0;
    dmx_data[12] = 0;
    
    // Visually update the sliders in real-time if we are on the config screen
    if (lv_screen_active() == scr_config) {
        update_sliders_from_dmx();
    }
}

/* 
 * --- UI Elements --- 
 */
static void slider_event_cb(lv_event_t * e) {
    update_activity();
    if(party_mode) return; // Prevent manual editing during party mode
    
    lv_obj_t * slider = lv_event_get_target(e);
    int ch = (int)(intptr_t)lv_event_get_user_data(e);
    int value = lv_slider_get_value(slider);
    
    // Map the slider (1-6) to the correct DMX array index based on the selected spotlight
    int dmx_ch = ch + ((current_spot - 1) * 6);
    dmx_data[dmx_ch] = (uint8_t)value;
    
    if (val_labels[ch]) {
        lv_label_set_text_fmt(val_labels[ch], "%d", value);
    }
}

static void target_selector_cb(lv_event_t * e) {
    update_activity();
    lv_obj_t * dropdown = lv_event_get_target(e);
    // Dropdown returns 0 for first option, 1 for second.
    current_spot = lv_dropdown_get_selected(dropdown) + 1; 
    
    // Re-sync all sliders to show the new spot's current colors
    update_sliders_from_dmx();
}

static void party_mode_cb(lv_event_t * e) {
    update_activity();
    lv_obj_t * sw = lv_event_get_target(e);
    party_mode = lv_obj_has_state(sw, LV_STATE_CHECKED);
}

static void idle_screen_click_cb(lv_event_t * e) {
    update_activity();
    lv_screen_load(scr_config); // Wake up to config screen
}

void update_sliders_from_dmx(void) {
    for (int i = 1; i <= 6; i++) {
        int dmx_ch = i + ((current_spot - 1) * 6);
        int val = dmx_data[dmx_ch];
        lv_slider_set_value(sliders[i], val, LV_ANIM_OFF);
        if (val_labels[i]) {
            lv_label_set_text_fmt(val_labels[i], "%d", val);
        }
    }
}

void create_vertical_slider(lv_obj_t * parent, const char * name, int x_offset, lv_color_t color, int ch) {
    lv_obj_t * slider = lv_slider_create(parent);
    lv_slider_set_range(slider, 0, 255);
    
    lv_obj_set_size(slider, 20, 240);
    lv_obj_align(slider, LV_ALIGN_TOP_MID, x_offset, 120);
    
    lv_obj_set_style_bg_color(slider, color, LV_PART_INDICATOR);
    lv_obj_set_style_bg_color(slider, color, LV_PART_KNOB); 
    
    lv_obj_t * label_name = lv_label_create(parent);
    lv_label_set_text(label_name, name);
    lv_obj_set_style_text_color(label_name, lv_color_hex(0xFFFFFF), 0);
    lv_obj_align_to(label_name, slider, LV_ALIGN_OUT_TOP_MID, 0, -10);
    
    lv_obj_t * label_val = lv_label_create(parent);
    lv_label_set_text(label_val, "0");
    lv_obj_set_style_text_color(label_val, lv_color_hex(0xFFFFFF), 0);
    lv_obj_align_to(label_val, slider, LV_ALIGN_OUT_BOTTOM_MID, 0, 10);
    
    sliders[ch] = slider;
    val_labels[ch] = label_val;
    
    lv_obj_add_event_cb(slider, slider_event_cb, LV_EVENT_VALUE_CHANGED, (void*)(intptr_t)ch);
}

// Procedural animation callback for the mirror ball sparkles
static void sparkle_anim_cb(void * var, int32_t v) {
    lv_obj_set_style_bg_opa((lv_obj_t*)var, v, 0);
}

void create_idle_screen(void) {
    scr_idle = lv_obj_create(NULL);
    lv_obj_set_style_bg_color(scr_idle, lv_color_hex(0x050505), 0);
    
    // Tap anywhere to wake up
    lv_obj_add_event_cb(scr_idle, idle_screen_click_cb, LV_EVENT_CLICKED, NULL);

    lv_obj_t * title = lv_label_create(scr_idle);
    lv_label_set_text(title, "Omer Mirror Ball Control");
    lv_obj_set_style_text_color(title, lv_color_hex(0x00E5FF), 0); // Neon Cyan
    lv_obj_set_style_text_font(title, &lv_font_montserrat_16, 0);
    lv_obj_align(title, LV_ALIGN_TOP_MID, 0, 60);

    // Procedural Mirror Ball (A dark circle filled with animated sparkles)
    lv_obj_t * ball = lv_obj_create(scr_idle);
    lv_obj_set_size(ball, 200, 200);
    lv_obj_align(ball, LV_ALIGN_CENTER, 0, 20);
    lv_obj_set_style_radius(ball, LV_RADIUS_CIRCLE, 0);
    lv_obj_set_style_bg_color(ball, lv_color_hex(0x222222), 0);
    lv_obj_set_style_border_color(ball, lv_color_hex(0x444444), 0);
    lv_obj_set_style_border_width(ball, 2, 0);
    lv_obj_remove_flag(ball, LV_OBJ_FLAG_SCROLLABLE);
    lv_obj_add_flag(ball, LV_OBJ_FLAG_EVENT_BUBBLE); // Pass clicks through to screen

    // Spawn 40 animated "mirrors"
    for (int i = 0; i < 40; i++) {
        lv_obj_t * mirror = lv_obj_create(ball);
        lv_obj_set_size(mirror, 15, 15);
        
        int r_x = (rand() % 160) - 80;
        int r_y = (rand() % 160) - 80;
        // Keep them roughly inside the circular clipping area
        if (r_x*r_x + r_y*r_y > 80*80) {
            r_x = r_x / 2;
            r_y = r_y / 2;
        }
        
        lv_obj_align(mirror, LV_ALIGN_CENTER, r_x, r_y);
        lv_obj_set_style_radius(mirror, 2, 0);
        lv_obj_set_style_bg_color(mirror, lv_color_hex(0xFFFFFF), 0);
        lv_obj_set_style_border_width(mirror, 0, 0);
        lv_obj_add_flag(mirror, LV_OBJ_FLAG_EVENT_BUBBLE);
        
        // Setup fade in/out animation looping indefinitely
        lv_anim_t a;
        lv_anim_init(&a);
        lv_anim_set_var(&a, mirror);
        lv_anim_set_exec_cb(&a, sparkle_anim_cb);
        lv_anim_set_values(&a, 20, 255);
        lv_anim_set_time(&a, (rand() % 800) + 400); 
        lv_anim_set_playback_time(&a, (rand() % 800) + 400);
        lv_anim_set_repeat_count(&a, LV_ANIM_REPEAT_INFINITE);
        lv_anim_set_delay(&a, rand() % 1000);
        lv_anim_start(&a);
    }
    
    lv_obj_t * sub = lv_label_create(scr_idle);
    lv_label_set_text(sub, "Tap anywhere to configure");
    lv_obj_set_style_text_color(sub, lv_color_hex(0x888888), 0);
    lv_obj_align(sub, LV_ALIGN_BOTTOM_MID, 0, -40);
}

void create_config_screen(void) {
    scr_config = lv_obj_create(NULL);
    lv_obj_set_style_bg_color(scr_config, lv_color_hex(0x111111), 0);
    lv_obj_add_event_cb(scr_config, screen_pressed_cb, LV_EVENT_PRESSED, NULL);

    // Target Selector
    lv_obj_t * dd = lv_dropdown_create(scr_config);
    lv_dropdown_set_options(dd, "Spotlight 1 (CH1-6)\nSpotlight 2 (CH7-12)");
    lv_obj_align(dd, LV_ALIGN_TOP_LEFT, 20, 20);
    lv_obj_add_event_cb(dd, target_selector_cb, LV_EVENT_VALUE_CHANGED, NULL);

    // Party Mode Switch
    lv_obj_t * sw = lv_switch_create(scr_config);
    lv_obj_align(sw, LV_ALIGN_TOP_RIGHT, -20, 20);
    lv_obj_add_event_cb(sw, party_mode_cb, LV_EVENT_VALUE_CHANGED, NULL);
    
    lv_obj_t * sw_lbl = lv_label_create(scr_config);
    lv_label_set_text(sw_lbl, "Party Mode");
    lv_obj_set_style_text_color(sw_lbl, lv_color_hex(0xFF00FF), 0);
    lv_obj_align_to(sw_lbl, sw, LV_ALIGN_OUT_LEFT_MID, -10, 0);

    // 6 Vertical sliders side-by-side
    create_vertical_slider(scr_config, "MODE",  -180, lv_color_hex(0xAAAAAA), 1);
    create_vertical_slider(scr_config, "RED",   -108, lv_color_hex(0xFF2222), 2);
    create_vertical_slider(scr_config, "GREEN", -36,  lv_color_hex(0x22FF22), 3);
    create_vertical_slider(scr_config, "BLUE",  36,   lv_color_hex(0x2222FF), 4);
    create_vertical_slider(scr_config, "WHITE", 108,  lv_color_hex(0xFFFFFF), 5);
    create_vertical_slider(scr_config, "FX",    180,  lv_color_hex(0xAA00FF), 6);
}

void app_main(void)
{
    bsp_display_start();
    bsp_display_backlight_on();
    bsp_display_lock(0);
    
    // Initialize required DMX states for Manual Mode
    dmx_data[1] = 255; // Spot 1 Mode
    dmx_data[7] = 255; // Spot 2 Mode
    
    create_idle_screen();
    create_config_screen();
    
    update_sliders_from_dmx();
    update_activity();
    
    lv_screen_load(scr_idle); // Start on Screensaver

    // Setup Automation Timers
    lv_timer_create(inactivity_timer_cb, 500, NULL);
    lv_timer_create(party_mode_timer_cb, 50, NULL); // 50ms tick for smooth sine waves

    bsp_display_unlock();

    ESP_LOGI(TAG, "Starting DMX Task...");
    xTaskCreate(dmx_task, "dmx_task", 4096, NULL, 5, NULL);
}
