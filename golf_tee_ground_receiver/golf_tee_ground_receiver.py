#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# GNU Radio Python Flow Graph
# Title: GOLF-TEE Ground Receiver
# Author: many: gr-digital, VE3IRR........WA1CYB, KF5IDY
# Description: Test Transceiver withTelemetry, AM, NBFM,WBFM,PSK31,CW-ID,Tone
# GNU Radio version: 3.10.9.2

from PyQt5 import Qt
from gnuradio import qtgui
from PyQt5 import QtCore
from PyQt5.QtCore import QObject, pyqtSlot
from gnuradio import analog
from gnuradio import blocks
from gnuradio import filter
from gnuradio.filter import firdes
from gnuradio import gr
from gnuradio.fft import window
import sys
import signal
from PyQt5 import Qt
from argparse import ArgumentParser
from gnuradio.eng_arg import eng_float, intx
from gnuradio import eng_notation
import os
import sip
import time
import threading



class golf_tee_ground_receiver(gr.top_block, Qt.QWidget):

    def __init__(self):
        gr.top_block.__init__(self, "GOLF-TEE Ground Receiver", catch_exceptions=True)
        Qt.QWidget.__init__(self)
        self.setWindowTitle("GOLF-TEE Ground Receiver")
        qtgui.util.check_set_qss()
        try:
            self.setWindowIcon(Qt.QIcon.fromTheme('gnuradio-grc'))
        except BaseException as exc:
            print(f"Qt GUI: Could not set Icon: {str(exc)}", file=sys.stderr)
        self.top_scroll_layout = Qt.QVBoxLayout()
        self.setLayout(self.top_scroll_layout)
        self.top_scroll = Qt.QScrollArea()
        self.top_scroll.setFrameStyle(Qt.QFrame.NoFrame)
        self.top_scroll_layout.addWidget(self.top_scroll)
        self.top_scroll.setWidgetResizable(True)
        self.top_widget = Qt.QWidget()
        self.top_scroll.setWidget(self.top_widget)
        self.top_layout = Qt.QVBoxLayout(self.top_widget)
        self.top_grid_layout = Qt.QGridLayout()
        self.top_layout.addLayout(self.top_grid_layout)

        self.settings = Qt.QSettings("GNU Radio", "golf_tee_ground_receiver")

        try:
            geometry = self.settings.value("geometry")
            if geometry:
                self.restoreGeometry(geometry)
        except BaseException as exc:
            print(f"Qt GUI: Could not restore geometry: {str(exc)}", file=sys.stderr)

        ##################################################
        # Variables
        ##################################################
        self.baseband_rate = baseband_rate = int(24e3)
        self.volume = volume = 0.1
        self.samp_rate_tx = samp_rate_tx = int(48e3*24)*2
        self.samp_rate = samp_rate = (48e3)*24*2
        self.rit = rit = 2000
        self.probe_variable = probe_variable = 0
        self.mode = mode = 2
        self.lsb_taps = lsb_taps = firdes.band_pass(1.0, baseband_rate, 10, 2.5e3, 100, window.WIN_HAMMING, 6.76)
        self.gain = gain = 60.0
        self.freq = freq = 162550000

        ##################################################
        # Blocks
        ##################################################

        self.probe_signal = blocks.probe_signal_f()
        self._volume_range = qtgui.Range(0.0, 1.0, 0.025, 0.1, 200)
        self._volume_win = qtgui.RangeWidget(self._volume_range, self.set_volume, "Volume", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._volume_win, 0, 3, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(3, 4):
            self.top_grid_layout.setColumnStretch(c, 1)
        self._rit_range = qtgui.Range(-5000, 5000, 1, 2000, 2000)
        self._rit_win = qtgui.RangeWidget(self._rit_range, self.set_rit, "Fine Tune", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._rit_win, 0, 1, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(1, 2):
            self.top_grid_layout.setColumnStretch(c, 1)
        def _probe_variable_probe():
          while True:

            val = self.probe_signal.level()
            try:
              try:
                self.doc.add_next_tick_callback(functools.partial(self.set_probe_variable,val))
              except AttributeError:
                self.set_probe_variable(val)
            except AttributeError:
              pass
            time.sleep(1.0 / (35))
        _probe_variable_thread = threading.Thread(target=_probe_variable_probe)
        _probe_variable_thread.daemon = True
        _probe_variable_thread.start()
        # Create the options list
        self._mode_options = [0, 1, 2, 3, 4]
        # Create the labels list
        self._mode_labels = ['AM(SYNC)', 'Band limited WBFM', 'USB', 'LSB', 'NBFM']
        # Create the combo box
        # Create the radio buttons
        self._mode_group_box = Qt.QGroupBox("Demodulation Type" + ": ")
        self._mode_box = Qt.QHBoxLayout()
        class variable_chooser_button_group(Qt.QButtonGroup):
            def __init__(self, parent=None):
                Qt.QButtonGroup.__init__(self, parent)
            @pyqtSlot(int)
            def updateButtonChecked(self, button_id):
                self.button(button_id).setChecked(True)
        self._mode_button_group = variable_chooser_button_group()
        self._mode_group_box.setLayout(self._mode_box)
        for i, _label in enumerate(self._mode_labels):
            radio_button = Qt.QRadioButton(_label)
            self._mode_box.addWidget(radio_button)
            self._mode_button_group.addButton(radio_button, i)
        self._mode_callback = lambda i: Qt.QMetaObject.invokeMethod(self._mode_button_group, "updateButtonChecked", Qt.Q_ARG("int", self._mode_options.index(i)))
        self._mode_callback(self.mode)
        self._mode_button_group.buttonClicked[int].connect(
            lambda i: self.set_mode(self._mode_options[i]))
        self.top_grid_layout.addWidget(self._mode_group_box, 1, 1, 1, 1)
        for r in range(1, 2):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(1, 2):
            self.top_grid_layout.setColumnStretch(c, 1)
        self._freq_range = qtgui.Range(25e6, 2e9, 1, 162550000, 2000)
        self._freq_win = qtgui.RangeWidget(self._freq_range, self.set_freq, "RX Frequency", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._freq_win, 0, 0, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 1):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.rational_resampler_xxx_5 = filter.rational_resampler_fff(
                interpolation=2,
                decimation=1,
                taps=[],
                fractional_bw=0)
        self.qtgui_number_sink_0 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_HORIZ,
            1,
            None # parent
        )
        self.qtgui_number_sink_0.set_update_time(0.10)
        self.qtgui_number_sink_0.set_title('')

        labels = ['S Meter', 'select out', '', '', '',
            '', '', '', '', '']
        units = ['>4.6kHz BW  dB relative', '', '', '', '',
            '', '', '', '', '']
        colors = [("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"),
            ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(1):
            self.qtgui_number_sink_0.set_min(i, -174+40+64)
            self.qtgui_number_sink_0.set_max(i, 0)
            self.qtgui_number_sink_0.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_0.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_0.set_label(i, labels[i])
            self.qtgui_number_sink_0.set_unit(i, units[i])
            self.qtgui_number_sink_0.set_factor(i, factor[i])

        self.qtgui_number_sink_0.enable_autoscale(False)
        self._qtgui_number_sink_0_win = sip.wrapinstance(self.qtgui_number_sink_0.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._qtgui_number_sink_0_win, 1, 0, 1, 1)
        for r in range(1, 2):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 1):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.qtgui_freq_sink_x_1 = qtgui.freq_sink_f(
            1024, #size
            window.WIN_BLACKMAN_hARRIS, #wintype
            0, #fc
            samp_rate, #bw
            "Output", #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_1.set_update_time(0.10)
        self.qtgui_freq_sink_x_1.set_y_axis((-140), 10)
        self.qtgui_freq_sink_x_1.set_y_label('Relative Gain', 'dB')
        self.qtgui_freq_sink_x_1.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.qtgui_freq_sink_x_1.enable_autoscale(False)
        self.qtgui_freq_sink_x_1.enable_grid(False)
        self.qtgui_freq_sink_x_1.set_fft_average(1.0)
        self.qtgui_freq_sink_x_1.enable_axis_labels(True)
        self.qtgui_freq_sink_x_1.enable_control_panel(False)
        self.qtgui_freq_sink_x_1.set_fft_window_normalized(False)


        self.qtgui_freq_sink_x_1.set_plot_pos_half(not True)

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_1.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_1.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_1.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_1.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_1.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_1_win = sip.wrapinstance(self.qtgui_freq_sink_x_1.qwidget(), Qt.QWidget)
        self.top_layout.addWidget(self._qtgui_freq_sink_x_1_win)
        self.qtgui_freq_sink_x_0 = qtgui.freq_sink_c(
            2048, #size
            window.WIN_BLACKMAN_hARRIS, #wintype
            (freq+rit), #fc
            (samp_rate*2*0+samp_rate_tx), #bw
            "Received Spectrum", #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_0.set_update_time(0.20)
        self.qtgui_freq_sink_x_0.set_y_axis((-100), (-20))
        self.qtgui_freq_sink_x_0.set_y_label('Relative Gain', 'dB')
        self.qtgui_freq_sink_x_0.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.qtgui_freq_sink_x_0.enable_autoscale(False)
        self.qtgui_freq_sink_x_0.enable_grid(True)
        self.qtgui_freq_sink_x_0.set_fft_average(1.0)
        self.qtgui_freq_sink_x_0.enable_axis_labels(True)
        self.qtgui_freq_sink_x_0.enable_control_panel(False)
        self.qtgui_freq_sink_x_0.set_fft_window_normalized(False)

        self.qtgui_freq_sink_x_0.disable_legend()


        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_0.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_0.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_0.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_0.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_0.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_0_win = sip.wrapinstance(self.qtgui_freq_sink_x_0.qwidget(), Qt.QWidget)
        self.top_grid_layout.addWidget(self._qtgui_freq_sink_x_0_win, 2, 0, 1, 4)
        for r in range(2, 3):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 4):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.low_pass_filter_1 = filter.fir_filter_ccf(
            (int((samp_rate/3)/baseband_rate)),
            firdes.low_pass(
                1,
                (samp_rate/3),
                2.2e3,
                100,
                window.WIN_HAMMING,
                6.76))
        self.low_pass_filter_0 = filter.fir_filter_ccf(
            (3*1),
            firdes.low_pass(
                1,
                (samp_rate/1),
                100e3,
                10e3,
                window.WIN_HAMMING,
                6.76))
        self._gain_range = qtgui.Range(0.0, 79, 1.0, 60.0, 200)
        self._gain_win = qtgui.RangeWidget(self._gain_range, self.set_gain, "RX Gain", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._gain_win, 0, 2, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(2, 3):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.freq_xlating_fir_filter_xxx_1 = filter.freq_xlating_fir_filter_ccc(1, [1.0], rit, baseband_rate)
        self.freq_xlating_fir_filter_xxx_0 = filter.freq_xlating_fir_filter_ccc(1, lsb_taps, (-2.5e3), baseband_rate)
        self.blocks_throttle2_0 = blocks.throttle( gr.sizeof_gr_complex*1, samp_rate, True, 0 if "auto" == "auto" else max( int(float(0.1) * samp_rate) if "auto" == "time" else int(0.1), 1) )
        self.blocks_selector_0 = blocks.selector(gr.sizeof_float*1,mode,0)
        self.blocks_selector_0.set_enabled(True)
        self.blocks_null_sink_2 = blocks.null_sink(gr.sizeof_float*1)
        self.blocks_nlog10_ff_0 = blocks.nlog10_ff(10, 1, (-132+76))
        self.blocks_multiply_xx_0 = blocks.multiply_vcc(1)
        self.blocks_multiply_const_vxx_0 = blocks.multiply_const_ff(volume)
        self.blocks_integrate_xx_0 = blocks.integrate_ff(2500, 1)
        self.blocks_complex_to_real_2 = blocks.complex_to_real(1)
        self.blocks_complex_to_real_0_0 = blocks.complex_to_real(1)
        self.blocks_complex_to_real_0 = blocks.complex_to_real(1)
        self.blocks_complex_to_mag_squared_0 = blocks.complex_to_mag_squared(1)
        self.blocks_add_xx_1 = blocks.add_vcc(1)
        self.band_pass_filter_2_0 = filter.fir_filter_ccc(
            1,
            firdes.complex_band_pass(
                1,
                baseband_rate,
                20,
                3.2e3,
                15,
                window.WIN_HAMMING,
                6.76))
        self.band_pass_filter_2 = filter.fir_filter_ccc(
            1,
            firdes.complex_band_pass(
                1,
                baseband_rate,
                (-3.2e3),
                (-20),
                15,
                window.WIN_HAMMING,
                6.76))
        self.band_pass_filter_1 = filter.fir_filter_ccc(
            1,
            firdes.complex_band_pass(
                1,
                baseband_rate,
                10,
                2.5e3,
                100,
                window.WIN_HAMMING,
                6.76))
        self.band_pass_filter_0 = filter.fir_filter_fff(
            1,
            firdes.band_pass(
                1,
                baseband_rate,
                20,
                (baseband_rate/2.5),
                60,
                window.WIN_HAMMING,
                6.76))
        self.analog_wfm_rcv_0 = analog.wfm_rcv(
        	quad_rate=(samp_rate/3),
        	audio_decimation=(16*2),
        )
        self.analog_pll_refout_cc_0_0 = analog.pll_refout_cc((3.14159/200), ((10*2*3.14159)/baseband_rate), ((-10*2*3.14159)/baseband_rate))
        self.analog_noise_source_x_0 = analog.noise_source_c(analog.GR_GAUSSIAN, 1, 0)
        self.analog_nbfm_rx_0 = analog.nbfm_rx(
        	audio_rate=24000,
        	quad_rate=24000,
        	tau=(5.305e-4),
        	max_dev=5e3,
          )
        self.analog_const_source_x_1 = analog.sig_source_f(0, analog.GR_CONST_WAVE, 0, 0, probe_variable)
        self.analog_agc_xx_0 = analog.agc_cc((1e-3), 0.300, 1.0, 1.0e10)


        ##################################################
        # Connections
        ##################################################
        self.connect((self.analog_agc_xx_0, 0), (self.analog_wfm_rcv_0, 0))
        self.connect((self.analog_agc_xx_0, 0), (self.low_pass_filter_1, 0))
        self.connect((self.analog_const_source_x_1, 0), (self.qtgui_number_sink_0, 0))
        self.connect((self.analog_nbfm_rx_0, 0), (self.blocks_selector_0, 4))
        self.connect((self.analog_noise_source_x_0, 0), (self.blocks_throttle2_0, 0))
        self.connect((self.analog_noise_source_x_0, 0), (self.qtgui_freq_sink_x_0, 0))
        self.connect((self.analog_pll_refout_cc_0_0, 0), (self.blocks_multiply_xx_0, 1))
        self.connect((self.analog_wfm_rcv_0, 0), (self.blocks_selector_0, 1))
        self.connect((self.band_pass_filter_0, 0), (self.blocks_selector_0, 0))
        self.connect((self.band_pass_filter_1, 0), (self.blocks_complex_to_real_0, 0))
        self.connect((self.band_pass_filter_2, 0), (self.blocks_add_xx_1, 0))
        self.connect((self.band_pass_filter_2_0, 0), (self.blocks_add_xx_1, 1))
        self.connect((self.blocks_add_xx_1, 0), (self.blocks_multiply_xx_0, 0))
        self.connect((self.blocks_complex_to_mag_squared_0, 0), (self.blocks_integrate_xx_0, 0))
        self.connect((self.blocks_complex_to_real_0, 0), (self.blocks_selector_0, 2))
        self.connect((self.blocks_complex_to_real_0_0, 0), (self.blocks_selector_0, 3))
        self.connect((self.blocks_complex_to_real_2, 0), (self.band_pass_filter_0, 0))
        self.connect((self.blocks_integrate_xx_0, 0), (self.blocks_nlog10_ff_0, 0))
        self.connect((self.blocks_multiply_const_vxx_0, 0), (self.rational_resampler_xxx_5, 0))
        self.connect((self.blocks_multiply_xx_0, 0), (self.blocks_complex_to_real_2, 0))
        self.connect((self.blocks_nlog10_ff_0, 0), (self.probe_signal, 0))
        self.connect((self.blocks_selector_0, 0), (self.blocks_multiply_const_vxx_0, 0))
        self.connect((self.blocks_throttle2_0, 0), (self.low_pass_filter_0, 0))
        self.connect((self.freq_xlating_fir_filter_xxx_0, 0), (self.blocks_complex_to_real_0_0, 0))
        self.connect((self.freq_xlating_fir_filter_xxx_1, 0), (self.analog_pll_refout_cc_0_0, 0))
        self.connect((self.freq_xlating_fir_filter_xxx_1, 0), (self.band_pass_filter_1, 0))
        self.connect((self.freq_xlating_fir_filter_xxx_1, 0), (self.band_pass_filter_2, 0))
        self.connect((self.freq_xlating_fir_filter_xxx_1, 0), (self.band_pass_filter_2_0, 0))
        self.connect((self.freq_xlating_fir_filter_xxx_1, 0), (self.blocks_complex_to_mag_squared_0, 0))
        self.connect((self.freq_xlating_fir_filter_xxx_1, 0), (self.freq_xlating_fir_filter_xxx_0, 0))
        self.connect((self.low_pass_filter_0, 0), (self.analog_agc_xx_0, 0))
        self.connect((self.low_pass_filter_1, 0), (self.analog_nbfm_rx_0, 0))
        self.connect((self.low_pass_filter_1, 0), (self.freq_xlating_fir_filter_xxx_1, 0))
        self.connect((self.rational_resampler_xxx_5, 0), (self.blocks_null_sink_2, 0))
        self.connect((self.rational_resampler_xxx_5, 0), (self.qtgui_freq_sink_x_1, 0))


    def closeEvent(self, event):
        self.settings = Qt.QSettings("GNU Radio", "golf_tee_ground_receiver")
        self.settings.setValue("geometry", self.saveGeometry())
        self.stop()
        self.wait()

        event.accept()

    def setStyleSheetFromFile(self, filename):
        try:
            if not os.path.exists(filename):
                filename = os.path.join(
                    gr.prefix(), "share", "gnuradio", "themes", filename)
            with open(filename) as ss:
                self.setStyleSheet(ss.read())
        except Exception as e:
            self.logger.error(f"setting stylesheet: {str(e)}")

    def get_baseband_rate(self):
        return self.baseband_rate

    def set_baseband_rate(self, baseband_rate):
        self.baseband_rate = baseband_rate
        self.set_lsb_taps(firdes.band_pass(1.0, self.baseband_rate, 10, 2.5e3, 100, window.WIN_HAMMING, 6.76))
        self.analog_pll_refout_cc_0_0.set_max_freq(((10*2*3.14159)/self.baseband_rate))
        self.analog_pll_refout_cc_0_0.set_min_freq(((-10*2*3.14159)/self.baseband_rate))
        self.band_pass_filter_0.set_taps(firdes.band_pass(1, self.baseband_rate, 20, (self.baseband_rate/2.5), 60, window.WIN_HAMMING, 6.76))
        self.band_pass_filter_1.set_taps(firdes.complex_band_pass(1, self.baseband_rate, 10, 2.5e3, 100, window.WIN_HAMMING, 6.76))
        self.band_pass_filter_2.set_taps(firdes.complex_band_pass(1, self.baseband_rate, (-3.2e3), (-20), 15, window.WIN_HAMMING, 6.76))
        self.band_pass_filter_2_0.set_taps(firdes.complex_band_pass(1, self.baseband_rate, 20, 3.2e3, 15, window.WIN_HAMMING, 6.76))

    def get_volume(self):
        return self.volume

    def set_volume(self, volume):
        self.volume = volume
        self.blocks_multiply_const_vxx_0.set_k(self.volume)

    def get_samp_rate_tx(self):
        return self.samp_rate_tx

    def set_samp_rate_tx(self, samp_rate_tx):
        self.samp_rate_tx = samp_rate_tx
        self.qtgui_freq_sink_x_0.set_frequency_range((self.freq+self.rit), (self.samp_rate*2*0+self.samp_rate_tx))

    def get_samp_rate(self):
        return self.samp_rate

    def set_samp_rate(self, samp_rate):
        self.samp_rate = samp_rate
        self.blocks_throttle2_0.set_sample_rate(self.samp_rate)
        self.low_pass_filter_0.set_taps(firdes.low_pass(1, (self.samp_rate/1), 100e3, 10e3, window.WIN_HAMMING, 6.76))
        self.low_pass_filter_1.set_taps(firdes.low_pass(1, (self.samp_rate/3), 2.2e3, 100, window.WIN_HAMMING, 6.76))
        self.qtgui_freq_sink_x_0.set_frequency_range((self.freq+self.rit), (self.samp_rate*2*0+self.samp_rate_tx))
        self.qtgui_freq_sink_x_1.set_frequency_range(0, self.samp_rate)

    def get_rit(self):
        return self.rit

    def set_rit(self, rit):
        self.rit = rit
        self.freq_xlating_fir_filter_xxx_1.set_center_freq(self.rit)
        self.qtgui_freq_sink_x_0.set_frequency_range((self.freq+self.rit), (self.samp_rate*2*0+self.samp_rate_tx))

    def get_probe_variable(self):
        return self.probe_variable

    def set_probe_variable(self, probe_variable):
        self.probe_variable = probe_variable
        self.analog_const_source_x_1.set_offset(self.probe_variable)

    def get_mode(self):
        return self.mode

    def set_mode(self, mode):
        self.mode = mode
        self._mode_callback(self.mode)
        self.blocks_selector_0.set_input_index(self.mode)

    def get_lsb_taps(self):
        return self.lsb_taps

    def set_lsb_taps(self, lsb_taps):
        self.lsb_taps = lsb_taps
        self.freq_xlating_fir_filter_xxx_0.set_taps(self.lsb_taps)

    def get_gain(self):
        return self.gain

    def set_gain(self, gain):
        self.gain = gain

    def get_freq(self):
        return self.freq

    def set_freq(self, freq):
        self.freq = freq
        self.qtgui_freq_sink_x_0.set_frequency_range((self.freq+self.rit), (self.samp_rate*2*0+self.samp_rate_tx))




def main(top_block_cls=golf_tee_ground_receiver, options=None):

    qapp = Qt.QApplication(sys.argv)

    tb = top_block_cls()

    tb.start()

    tb.setStyleSheetFromFile("/usr/share/gnuradio/themes/plain.qss")
    tb.show()

    def sig_handler(sig=None, frame=None):
        tb.stop()
        tb.wait()

        Qt.QApplication.quit()

    signal.signal(signal.SIGINT, sig_handler)
    signal.signal(signal.SIGTERM, sig_handler)

    timer = Qt.QTimer()
    timer.start(500)
    timer.timeout.connect(lambda: None)

    qapp.exec_()

if __name__ == '__main__':
    main()
