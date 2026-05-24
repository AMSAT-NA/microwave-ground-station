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
from gnuradio import audio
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
from gnuradio import iio
import os
import sip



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
        self.rit = rit = -7000
        self.mode = mode = 5
        self.lsb_taps = lsb_taps = firdes.band_pass(1.0, baseband_rate, 10, 2.5e3, 100, window.WIN_HAMMING, 6.76)
        self.gain = gain = 60.0
        self.freq = freq = 1264500000

        ##################################################
        # Blocks
        ##################################################

        self._volume_range = qtgui.Range(0.0, 10, 0.025, 0.1, 200)
        self._volume_win = qtgui.RangeWidget(self._volume_range, self.set_volume, "Volume", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._volume_win, 0, 3, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(3, 4):
            self.top_grid_layout.setColumnStretch(c, 1)
        self._rit_range = qtgui.Range(-10000, 10000, 1, -7000, 2000)
        self._rit_win = qtgui.RangeWidget(self._rit_range, self.set_rit, "Fine Tune", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._rit_win, 0, 1, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(1, 2):
            self.top_grid_layout.setColumnStretch(c, 1)
        # Create the options list
        self._mode_options = [0, 1, 2, 3, 4, 5]
        # Create the labels list
        self._mode_labels = ['AM', 'WBFM', 'USB', 'LSB', 'NBFM', 'Carrier']
        # Create the combo box
        self._mode_tool_bar = Qt.QToolBar(self)
        self._mode_tool_bar.addWidget(Qt.QLabel("Receiver Mode" + ": "))
        self._mode_combo_box = Qt.QComboBox()
        self._mode_tool_bar.addWidget(self._mode_combo_box)
        for _label in self._mode_labels: self._mode_combo_box.addItem(_label)
        self._mode_callback = lambda i: Qt.QMetaObject.invokeMethod(self._mode_combo_box, "setCurrentIndex", Qt.Q_ARG("int", self._mode_options.index(i)))
        self._mode_callback(self.mode)
        self._mode_combo_box.currentIndexChanged.connect(
            lambda i: self.set_mode(self._mode_options[i]))
        # Create the radio buttons
        self.top_layout.addWidget(self._mode_tool_bar)
        self._gain_range = qtgui.Range(0.0, 79, 1.0, 60.0, 200)
        self._gain_win = qtgui.RangeWidget(self._gain_range, self.set_gain, "RX Gain", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._gain_win, 0, 2, 1, 1)
        for r in range(0, 1):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(2, 3):
            self.top_grid_layout.setColumnStretch(c, 1)
        self._freq_range = qtgui.Range(25e6, 6e9, 10, 1264500000, 2000)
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
        self.rational_resampler_xxx_0 = filter.rational_resampler_fff(
                interpolation=1,
                decimation=96,
                taps=[],
                fractional_bw=0)
        self.qtgui_freq_sink_x_2_0 = qtgui.freq_sink_c(
            16384, #size
            window.WIN_BLACKMAN_hARRIS, #wintype
            0, #fc
            samp_rate_tx, #bw
            "Carrier RX", #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_2_0.set_update_time(0.30)
        self.qtgui_freq_sink_x_2_0.set_y_axis((-90), 0)
        self.qtgui_freq_sink_x_2_0.set_y_label('Relative Gain', 'dB')
        self.qtgui_freq_sink_x_2_0.set_trigger_mode(qtgui.TRIG_MODE_AUTO, 0.0, 0, "")
        self.qtgui_freq_sink_x_2_0.enable_autoscale(False)
        self.qtgui_freq_sink_x_2_0.enable_grid(True)
        self.qtgui_freq_sink_x_2_0.set_fft_average(1.0)
        self.qtgui_freq_sink_x_2_0.enable_axis_labels(True)
        self.qtgui_freq_sink_x_2_0.enable_control_panel(True)
        self.qtgui_freq_sink_x_2_0.set_fft_window_normalized(False)

        self.qtgui_freq_sink_x_2_0.disable_legend()


        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [2, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["red", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_2_0.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_2_0.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_2_0.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_2_0.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_2_0.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_2_0_win = sip.wrapinstance(self.qtgui_freq_sink_x_2_0.qwidget(), Qt.QWidget)
        self.top_layout.addWidget(self._qtgui_freq_sink_x_2_0_win)
        self.qtgui_freq_sink_x_2 = qtgui.freq_sink_c(
            16384, #size
            window.WIN_BLACKMAN_hARRIS, #wintype
            (freq*1), #fc
            samp_rate_tx, #bw
            "Receive Pluto", #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_2.set_update_time(0.30)
        self.qtgui_freq_sink_x_2.set_y_axis((-90), 0)
        self.qtgui_freq_sink_x_2.set_y_label('Relative Gain', 'dB')
        self.qtgui_freq_sink_x_2.set_trigger_mode(qtgui.TRIG_MODE_AUTO, 0.0, 0, "")
        self.qtgui_freq_sink_x_2.enable_autoscale(False)
        self.qtgui_freq_sink_x_2.enable_grid(True)
        self.qtgui_freq_sink_x_2.set_fft_average(1.0)
        self.qtgui_freq_sink_x_2.enable_axis_labels(True)
        self.qtgui_freq_sink_x_2.enable_control_panel(False)
        self.qtgui_freq_sink_x_2.set_fft_window_normalized(False)

        self.qtgui_freq_sink_x_2.disable_legend()


        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [2, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["red", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_2.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_2.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_2.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_2.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_2.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_2_win = sip.wrapinstance(self.qtgui_freq_sink_x_2.qwidget(), Qt.QWidget)
        self.top_layout.addWidget(self._qtgui_freq_sink_x_2_win)
        self.qtgui_freq_sink_x_1 = qtgui.freq_sink_f(
            1024, #size
            window.WIN_BLACKMAN_hARRIS, #wintype
            0, #fc
            samp_rate, #bw
            "Audio", #name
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
        self.iio_pluto_source_0 = iio.fmcomms2_source_fc32('usb:3.3.5' if 'usb:3.3.5' else iio.get_pluto_uri(), [True, True], 32768)
        self.iio_pluto_source_0.set_len_tag_key('packet_len')
        self.iio_pluto_source_0.set_frequency((int(freq+rit)))
        self.iio_pluto_source_0.set_samplerate((int(samp_rate/1)))
        self.iio_pluto_source_0.set_gain_mode(0, 'manual')
        self.iio_pluto_source_0.set_gain(0, gain)
        self.iio_pluto_source_0.set_quadrature(True)
        self.iio_pluto_source_0.set_rfdc(True)
        self.iio_pluto_source_0.set_bbdc(True)
        self.iio_pluto_source_0.set_filter_params('Auto', '', 0, 0)
        self.blocks_selector_0 = blocks.selector(gr.sizeof_float*1,mode,0)
        self.blocks_selector_0.set_enabled(True)
        self.blocks_null_source_0_4_1_2 = blocks.null_source(gr.sizeof_float*1)
        self.blocks_null_source_0_4_1_1 = blocks.null_source(gr.sizeof_float*1)
        self.blocks_null_source_0_4_1_0 = blocks.null_source(gr.sizeof_float*1)
        self.blocks_null_source_0_4_1 = blocks.null_source(gr.sizeof_float*1)
        self.blocks_null_source_0_4_0 = blocks.null_source(gr.sizeof_float*1)
        self.blocks_null_sink_2 = blocks.null_sink(gr.sizeof_float*1)
        self.blocks_multiply_xx_2 = blocks.multiply_vcc(1)
        self.blocks_multiply_const_vxx_0 = blocks.multiply_const_ff(volume)
        self.blocks_complex_to_real_1 = blocks.complex_to_real(1)
        self.band_pass_filter_3 = filter.fir_filter_fff(
            1,
            firdes.band_pass(
                1,
                (samp_rate/96),
                4900,
                5100,
                200,
                window.WIN_HAMMING,
                6.76))
        self.audio_sink_0_0 = audio.sink(48000, 'default', True)
        self.analog_sig_source_x_4_0 = analog.sig_source_c(samp_rate_tx, analog.GR_COS_WAVE, 600e3, 1, 0, 0)


        ##################################################
        # Connections
        ##################################################
        self.connect((self.analog_sig_source_x_4_0, 0), (self.blocks_multiply_xx_2, 0))
        self.connect((self.band_pass_filter_3, 0), (self.blocks_selector_0, 5))
        self.connect((self.blocks_complex_to_real_1, 0), (self.rational_resampler_xxx_0, 0))
        self.connect((self.blocks_multiply_const_vxx_0, 0), (self.rational_resampler_xxx_5, 0))
        self.connect((self.blocks_multiply_xx_2, 0), (self.blocks_complex_to_real_1, 0))
        self.connect((self.blocks_multiply_xx_2, 0), (self.qtgui_freq_sink_x_2_0, 0))
        self.connect((self.blocks_null_source_0_4_0, 0), (self.blocks_selector_0, 4))
        self.connect((self.blocks_null_source_0_4_1, 0), (self.blocks_selector_0, 3))
        self.connect((self.blocks_null_source_0_4_1_0, 0), (self.blocks_selector_0, 2))
        self.connect((self.blocks_null_source_0_4_1_1, 0), (self.blocks_selector_0, 1))
        self.connect((self.blocks_null_source_0_4_1_2, 0), (self.blocks_selector_0, 0))
        self.connect((self.blocks_selector_0, 0), (self.blocks_multiply_const_vxx_0, 0))
        self.connect((self.iio_pluto_source_0, 0), (self.blocks_multiply_xx_2, 1))
        self.connect((self.iio_pluto_source_0, 0), (self.qtgui_freq_sink_x_2, 0))
        self.connect((self.rational_resampler_xxx_0, 0), (self.band_pass_filter_3, 0))
        self.connect((self.rational_resampler_xxx_5, 0), (self.audio_sink_0_0, 0))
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

    def get_volume(self):
        return self.volume

    def set_volume(self, volume):
        self.volume = volume
        self.blocks_multiply_const_vxx_0.set_k(self.volume)

    def get_samp_rate_tx(self):
        return self.samp_rate_tx

    def set_samp_rate_tx(self, samp_rate_tx):
        self.samp_rate_tx = samp_rate_tx
        self.analog_sig_source_x_4_0.set_sampling_freq(self.samp_rate_tx)
        self.qtgui_freq_sink_x_2.set_frequency_range((self.freq*1), self.samp_rate_tx)
        self.qtgui_freq_sink_x_2_0.set_frequency_range(0, self.samp_rate_tx)

    def get_samp_rate(self):
        return self.samp_rate

    def set_samp_rate(self, samp_rate):
        self.samp_rate = samp_rate
        self.band_pass_filter_3.set_taps(firdes.band_pass(1, (self.samp_rate/96), 4900, 5100, 200, window.WIN_HAMMING, 6.76))
        self.iio_pluto_source_0.set_samplerate((int(self.samp_rate/1)))
        self.qtgui_freq_sink_x_1.set_frequency_range(0, self.samp_rate)

    def get_rit(self):
        return self.rit

    def set_rit(self, rit):
        self.rit = rit
        self.iio_pluto_source_0.set_frequency((int(self.freq+self.rit)))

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

    def get_gain(self):
        return self.gain

    def set_gain(self, gain):
        self.gain = gain
        self.iio_pluto_source_0.set_gain(0, self.gain)

    def get_freq(self):
        return self.freq

    def set_freq(self, freq):
        self.freq = freq
        self.iio_pluto_source_0.set_frequency((int(self.freq+self.rit)))
        self.qtgui_freq_sink_x_2.set_frequency_range((self.freq*1), self.samp_rate_tx)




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
