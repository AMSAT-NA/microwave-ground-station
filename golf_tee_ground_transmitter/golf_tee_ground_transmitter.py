#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# GNU Radio Python Flow Graph
# Title: GOLF-TEE Ground Transmitter
# Author: many: gr-digital, VE3IRR........WA1CYB, KF5IDY
# Description: Test Transceiver withTelemetry, AM, NBFM,WBFM,PSK31,CW-ID,Tone
# GNU Radio version: 3.10.9.2

from PyQt5 import Qt
from gnuradio import qtgui
from PyQt5 import QtCore
from gnuradio import analog
from gnuradio import blocks
import pmt
from gnuradio import digital
from gnuradio import fec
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
from gnuradio import network
import sip



class golf_tee_ground_transmitter(gr.top_block, Qt.QWidget):

    def __init__(self, hdr_const=digital.constellation_calcdist((digital.psk_2()[0]), (digital.psk_2()[1]), 2, 1).base(), pld_const=digital.constellation_calcdist((digital.psk_2()[0]), (digital.psk_2()[1]), 2, 1).base(), psf_taps=[0,]):
        gr.top_block.__init__(self, "GOLF-TEE Ground Transmitter", catch_exceptions=True)
        Qt.QWidget.__init__(self)
        self.setWindowTitle("GOLF-TEE Ground Transmitter")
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

        self.settings = Qt.QSettings("GNU Radio", "golf_tee_ground_transmitter")

        try:
            geometry = self.settings.value("geometry")
            if geometry:
                self.restoreGeometry(geometry)
        except BaseException as exc:
            print(f"Qt GUI: Could not restore geometry: {str(exc)}", file=sys.stderr)

        ##################################################
        # Parameters
        ##################################################
        self.hdr_const = hdr_const
        self.pld_const = pld_const
        self.psf_taps = psf_taps

        ##################################################
        # Variables
        ##################################################
        self.nfilts = nfilts = int(32)
        self.Const_PLD = Const_PLD = digital.constellation_calcdist(digital.psk_2()[0], digital.psk_2()[1],
        2, 1, digital.constellation.AMPLITUDE_NORMALIZATION).base()
        self.Const_PLD.set_npwr(1.0)
        self.Const_PLD.gen_soft_dec_lut(8)
        self.taps_per_filt = taps_per_filt = len(psf_taps)/nfilts
        self.sps = sps = int(2)
        self.rep = rep = int(1)
        self.rate = rate = int(2)
        self.polys = polys = [109, 79]
        self.k = k = 7
        self.hdr_format = hdr_format = digital.header_format_counter(digital.packet_utils.default_access_code, 3, Const_PLD.bits_per_symbol())
        self.eb = eb = float(0.22)
        self.wbfm_enable = wbfm_enable = True
        self.usb_enable = usb_enable = True
        self.tx_rrc_taps = tx_rrc_taps = firdes.root_raised_cosine(nfilts, nfilts,1.0, eb, (5*sps*nfilts))
        self.samp_rate_tx = samp_rate_tx = int(48e3*24)*2
        self.samp_rate_0 = samp_rate_0 = (2*2048e3)*0+int(48e3*48)*1/1
        self.samp_rate = samp_rate = (48e3)*24*2
        self.rx_rrc_taps = rx_rrc_taps = firdes.root_raised_cosine(nfilts, nfilts*sps,1.0, eb, (11*sps*nfilts))
        self.nbfm_enable = nbfm_enable = True
        self.lsb_enable = lsb_enable = True
        self.gain_tx = gain_tx = 10.0
        self.freq_tx = freq_tx = 1264500000
        self.filt_delay = filt_delay = int(1+(taps_per_filt-1)//2)
        self.enc_hdr = enc_hdr = fec.repetition_encoder_make(8000, rep)
        self.enc = enc = fec.cc_encoder_make(8000,k, rate, polys, 0, fec.CC_TERMINATED, False)
        self.dec_hdr = dec_hdr = fec.repetition_decoder.make(hdr_format.header_nbits(),rep, 0.5)
        self.dec = dec = fec.cc_decoder.make(8000,k, rate, polys, 0, (-1), fec.CC_TERMINATED, False)
        self.data_enable = data_enable = True
        self.cw_enable = cw_enable = False
        self.carrier_enable = carrier_enable = False
        self.bpsk_enable = bpsk_enable = True
        self.bpsk_constellation = bpsk_constellation = digital.constellation_bpsk().base()
        self.bpsk_constellation.set_npwr(1.0)
        self.audio_rate = audio_rate = int(48000)
        self.amp = amp = 1
        self.am_enable = am_enable = True
        self.Const_HDR = Const_HDR = digital.constellation_calcdist(digital.psk_2()[0], digital.psk_2()[1],
        2, 1, digital.constellation.AMPLITUDE_NORMALIZATION).base()
        self.Const_HDR.set_npwr(1.0)
        self.Const_HDR.gen_soft_dec_lut(8)

        ##################################################
        # Blocks
        ##################################################

        self._freq_tx_range = qtgui.Range(25e6, 6e9, 10, 1264500000, 2000)
        self._freq_tx_win = qtgui.RangeWidget(self._freq_tx_range, self.set_freq_tx, "TX Frequency", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._freq_tx_win, 4, 0, 1, 1)
        for r in range(4, 5):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 1):
            self.top_grid_layout.setColumnStretch(c, 1)
        _cw_enable_check_box = Qt.QCheckBox("Enable CW")
        self._cw_enable_choices = {True: 1, False: 0}
        self._cw_enable_choices_inv = dict((v,k) for k,v in self._cw_enable_choices.items())
        self._cw_enable_callback = lambda i: Qt.QMetaObject.invokeMethod(_cw_enable_check_box, "setChecked", Qt.Q_ARG("bool", self._cw_enable_choices_inv[i]))
        self._cw_enable_callback(self.cw_enable)
        _cw_enable_check_box.stateChanged.connect(lambda i: self.set_cw_enable(self._cw_enable_choices[bool(i)]))
        self.top_layout.addWidget(_cw_enable_check_box)
        _carrier_enable_check_box = Qt.QCheckBox("Enable Carrier")
        self._carrier_enable_choices = {True: 1, False: 0}
        self._carrier_enable_choices_inv = dict((v,k) for k,v in self._carrier_enable_choices.items())
        self._carrier_enable_callback = lambda i: Qt.QMetaObject.invokeMethod(_carrier_enable_check_box, "setChecked", Qt.Q_ARG("bool", self._carrier_enable_choices_inv[i]))
        self._carrier_enable_callback(self.carrier_enable)
        _carrier_enable_check_box.stateChanged.connect(lambda i: self.set_carrier_enable(self._carrier_enable_choices[bool(i)]))
        self.top_layout.addWidget(_carrier_enable_check_box)
        _wbfm_enable_check_box = Qt.QCheckBox("Enable WBFM")
        self._wbfm_enable_choices = {True: 1, False: 0}
        self._wbfm_enable_choices_inv = dict((v,k) for k,v in self._wbfm_enable_choices.items())
        self._wbfm_enable_callback = lambda i: Qt.QMetaObject.invokeMethod(_wbfm_enable_check_box, "setChecked", Qt.Q_ARG("bool", self._wbfm_enable_choices_inv[i]))
        self._wbfm_enable_callback(self.wbfm_enable)
        _wbfm_enable_check_box.stateChanged.connect(lambda i: self.set_wbfm_enable(self._wbfm_enable_choices[bool(i)]))
        self.top_layout.addWidget(_wbfm_enable_check_box)
        _usb_enable_check_box = Qt.QCheckBox("Enable USB")
        self._usb_enable_choices = {True: 1, False: 0}
        self._usb_enable_choices_inv = dict((v,k) for k,v in self._usb_enable_choices.items())
        self._usb_enable_callback = lambda i: Qt.QMetaObject.invokeMethod(_usb_enable_check_box, "setChecked", Qt.Q_ARG("bool", self._usb_enable_choices_inv[i]))
        self._usb_enable_callback(self.usb_enable)
        _usb_enable_check_box.stateChanged.connect(lambda i: self.set_usb_enable(self._usb_enable_choices[bool(i)]))
        self.top_layout.addWidget(_usb_enable_check_box)
        self.root_raised_cosine_filter_1 = filter.fir_filter_ccf(
            1,
            firdes.root_raised_cosine(
                1,
                audio_rate,
                5,
                0.35,
                200))
        self.root_raised_cosine_filter_0 = filter.fir_filter_ccf(
            1,
            firdes.root_raised_cosine(
                1,
                audio_rate,
                5,
                0.35,
                200))
        self.rational_resampler_xxx_2 = filter.rational_resampler_ccc(
                interpolation=samp_rate_tx,
                decimation=audio_rate,
                taps=[],
                fractional_bw=0)
        self.qtgui_freq_sink_x_2 = qtgui.freq_sink_c(
            16384, #size
            window.WIN_BLACKMAN_hARRIS, #wintype
            (freq_tx*1), #fc
            samp_rate_tx, #bw
            "Transmit Pluto", #name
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
        self.top_grid_layout.addWidget(self._qtgui_freq_sink_x_2_win, 3, 0, 1, 4)
        for r in range(3, 4):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 4):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.network_udp_sink_0 = network.udp_sink(gr.sizeof_gr_complex, 1, '127.0.0.1', 2000, 0, 1472, False)
        _nbfm_enable_check_box = Qt.QCheckBox("Enable NBFM")
        self._nbfm_enable_choices = {True: 1, False: 0}
        self._nbfm_enable_choices_inv = dict((v,k) for k,v in self._nbfm_enable_choices.items())
        self._nbfm_enable_callback = lambda i: Qt.QMetaObject.invokeMethod(_nbfm_enable_check_box, "setChecked", Qt.Q_ARG("bool", self._nbfm_enable_choices_inv[i]))
        self._nbfm_enable_callback(self.nbfm_enable)
        _nbfm_enable_check_box.stateChanged.connect(lambda i: self.set_nbfm_enable(self._nbfm_enable_choices[bool(i)]))
        self.top_layout.addWidget(_nbfm_enable_check_box)
        _lsb_enable_check_box = Qt.QCheckBox("Enable LSB")
        self._lsb_enable_choices = {True: 1, False: 0}
        self._lsb_enable_choices_inv = dict((v,k) for k,v in self._lsb_enable_choices.items())
        self._lsb_enable_callback = lambda i: Qt.QMetaObject.invokeMethod(_lsb_enable_check_box, "setChecked", Qt.Q_ARG("bool", self._lsb_enable_choices_inv[i]))
        self._lsb_enable_callback(self.lsb_enable)
        _lsb_enable_check_box.stateChanged.connect(lambda i: self.set_lsb_enable(self._lsb_enable_choices[bool(i)]))
        self.top_layout.addWidget(_lsb_enable_check_box)
        self._gain_tx_range = qtgui.Range(0.0, 40, 1.0, 10.0, 200)
        self._gain_tx_win = qtgui.RangeWidget(self._gain_tx_range, self.set_gain_tx, "Tx Atten (Pluto)", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._gain_tx_win, 4, 1, 1, 1)
        for r in range(4, 5):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(1, 2):
            self.top_grid_layout.setColumnStretch(c, 1)
        _data_enable_check_box = Qt.QCheckBox("Enable Data")
        self._data_enable_choices = {True: 1, False: 0}
        self._data_enable_choices_inv = dict((v,k) for k,v in self._data_enable_choices.items())
        self._data_enable_callback = lambda i: Qt.QMetaObject.invokeMethod(_data_enable_check_box, "setChecked", Qt.Q_ARG("bool", self._data_enable_choices_inv[i]))
        self._data_enable_callback(self.data_enable)
        _data_enable_check_box.stateChanged.connect(lambda i: self.set_data_enable(self._data_enable_choices[bool(i)]))
        self.top_layout.addWidget(_data_enable_check_box)
        _bpsk_enable_check_box = Qt.QCheckBox("Enable BPSK")
        self._bpsk_enable_choices = {True: 1, False: 0}
        self._bpsk_enable_choices_inv = dict((v,k) for k,v in self._bpsk_enable_choices.items())
        self._bpsk_enable_callback = lambda i: Qt.QMetaObject.invokeMethod(_bpsk_enable_check_box, "setChecked", Qt.Q_ARG("bool", self._bpsk_enable_choices_inv[i]))
        self._bpsk_enable_callback(self.bpsk_enable)
        _bpsk_enable_check_box.stateChanged.connect(lambda i: self.set_bpsk_enable(self._bpsk_enable_choices[bool(i)]))
        self.top_layout.addWidget(_bpsk_enable_check_box)
        self.blocks_throttle2_1 = blocks.throttle( gr.sizeof_gr_complex*1, samp_rate, True, 0 if "auto" == "auto" else max( int(float(0.1) * samp_rate) if "auto" == "time" else int(0.1), 1) )
        self.blocks_repeat_1 = blocks.repeat(gr.sizeof_gr_complex*1, int(3))
        self.blocks_null_source_1_1 = blocks.null_source(gr.sizeof_gr_complex*1)
        self.blocks_null_source_0_2 = blocks.null_source(gr.sizeof_gr_complex*1)
        self.blocks_null_source_0_1 = blocks.null_source(gr.sizeof_gr_complex*1)
        self.blocks_null_source_0 = blocks.null_source(gr.sizeof_gr_complex*1)
        self.blocks_multiply_xx_5 = blocks.multiply_vcc(1)
        self.blocks_multiply_xx_4 = blocks.multiply_vcc(1)
        self.blocks_multiply_const_vxx_2 = blocks.multiply_const_cc(.07)
        self.blocks_multiply_const_vxx_0_0_1_0_0_0_0_0 = blocks.multiply_const_cc(carrier_enable)
        self.blocks_multiply_const_vxx_0_0_1_0_0_0 = blocks.multiply_const_cc(cw_enable)
        self.blocks_file_source_1_0 = blocks.file_source(gr.sizeof_gr_complex*1, '/media/psf/Dropbox/Cabinet1/AMSAT/ASCENT/Microwave Ground Station/wrk/golf_tee_ground_transmitter/id_msg.vec', True, 0, 0)
        self.blocks_file_source_1_0.set_begin_tag(pmt.PMT_NIL)
        self.blocks_add_xx_2 = blocks.add_vcc(1)
        self.blocks_add_xx_0 = blocks.add_vcc(1)
        self.analog_sig_source_x_6_0 = analog.sig_source_c(audio_rate, analog.GR_COS_WAVE, 5e3, (1/1), 0, 0)
        self.analog_sig_source_x_5 = analog.sig_source_c(audio_rate, analog.GR_COS_WAVE, 5000, 1, 0, 0)
        self.analog_sig_source_x_4 = analog.sig_source_c(samp_rate_tx, analog.GR_COS_WAVE, (-600e3), 1, 0, 0)
        _am_enable_check_box = Qt.QCheckBox("Enable AM")
        self._am_enable_choices = {True: 1, False: 0}
        self._am_enable_choices_inv = dict((v,k) for k,v in self._am_enable_choices.items())
        self._am_enable_callback = lambda i: Qt.QMetaObject.invokeMethod(_am_enable_check_box, "setChecked", Qt.Q_ARG("bool", self._am_enable_choices_inv[i]))
        self._am_enable_callback(self.am_enable)
        _am_enable_check_box.stateChanged.connect(lambda i: self.set_am_enable(self._am_enable_choices[bool(i)]))
        self.top_layout.addWidget(_am_enable_check_box)


        ##################################################
        # Connections
        ##################################################
        self.connect((self.analog_sig_source_x_4, 0), (self.blocks_multiply_xx_4, 1))
        self.connect((self.analog_sig_source_x_5, 0), (self.blocks_multiply_xx_5, 1))
        self.connect((self.analog_sig_source_x_6_0, 0), (self.blocks_multiply_const_vxx_0_0_1_0_0_0_0_0, 0))
        self.connect((self.blocks_add_xx_0, 0), (self.blocks_multiply_const_vxx_2, 0))
        self.connect((self.blocks_add_xx_0, 0), (self.qtgui_freq_sink_x_2, 0))
        self.connect((self.blocks_add_xx_2, 0), (self.rational_resampler_xxx_2, 0))
        self.connect((self.blocks_file_source_1_0, 0), (self.blocks_repeat_1, 0))
        self.connect((self.blocks_multiply_const_vxx_0_0_1_0_0_0, 0), (self.blocks_add_xx_2, 2))
        self.connect((self.blocks_multiply_const_vxx_0_0_1_0_0_0_0_0, 0), (self.blocks_add_xx_2, 0))
        self.connect((self.blocks_multiply_const_vxx_2, 0), (self.blocks_throttle2_1, 0))
        self.connect((self.blocks_multiply_xx_4, 0), (self.blocks_add_xx_0, 1))
        self.connect((self.blocks_multiply_xx_5, 0), (self.blocks_multiply_const_vxx_0_0_1_0_0_0, 0))
        self.connect((self.blocks_null_source_0, 0), (self.blocks_add_xx_0, 0))
        self.connect((self.blocks_null_source_0_1, 0), (self.blocks_add_xx_0, 2))
        self.connect((self.blocks_null_source_0_2, 0), (self.blocks_add_xx_0, 3))
        self.connect((self.blocks_null_source_1_1, 0), (self.blocks_add_xx_2, 1))
        self.connect((self.blocks_repeat_1, 0), (self.root_raised_cosine_filter_1, 0))
        self.connect((self.blocks_throttle2_1, 0), (self.network_udp_sink_0, 0))
        self.connect((self.rational_resampler_xxx_2, 0), (self.blocks_multiply_xx_4, 0))
        self.connect((self.root_raised_cosine_filter_0, 0), (self.blocks_multiply_xx_5, 0))
        self.connect((self.root_raised_cosine_filter_1, 0), (self.root_raised_cosine_filter_0, 0))


    def closeEvent(self, event):
        self.settings = Qt.QSettings("GNU Radio", "golf_tee_ground_transmitter")
        self.settings.setValue("geometry", self.saveGeometry())
        self.stop()
        self.wait()

        event.accept()

    def get_hdr_const(self):
        return self.hdr_const

    def set_hdr_const(self, hdr_const):
        self.hdr_const = hdr_const

    def get_pld_const(self):
        return self.pld_const

    def set_pld_const(self, pld_const):
        self.pld_const = pld_const

    def get_psf_taps(self):
        return self.psf_taps

    def set_psf_taps(self, psf_taps):
        self.psf_taps = psf_taps
        self.set_taps_per_filt(len(self.psf_taps)/self.nfilts)

    def get_nfilts(self):
        return self.nfilts

    def set_nfilts(self, nfilts):
        self.nfilts = nfilts
        self.set_rx_rrc_taps(firdes.root_raised_cosine(self.nfilts, self.nfilts*self.sps, 1.0, self.eb, (11*self.sps*self.nfilts)))
        self.set_taps_per_filt(len(self.psf_taps)/self.nfilts)
        self.set_tx_rrc_taps(firdes.root_raised_cosine(self.nfilts, self.nfilts, 1.0, self.eb, (5*self.sps*self.nfilts)))

    def get_Const_PLD(self):
        return self.Const_PLD

    def set_Const_PLD(self, Const_PLD):
        self.Const_PLD = Const_PLD

    def get_taps_per_filt(self):
        return self.taps_per_filt

    def set_taps_per_filt(self, taps_per_filt):
        self.taps_per_filt = taps_per_filt
        self.set_filt_delay(int(1+(self.taps_per_filt-1)//2))

    def get_sps(self):
        return self.sps

    def set_sps(self, sps):
        self.sps = sps
        self.set_rx_rrc_taps(firdes.root_raised_cosine(self.nfilts, self.nfilts*self.sps, 1.0, self.eb, (11*self.sps*self.nfilts)))
        self.set_tx_rrc_taps(firdes.root_raised_cosine(self.nfilts, self.nfilts, 1.0, self.eb, (5*self.sps*self.nfilts)))

    def get_rep(self):
        return self.rep

    def set_rep(self, rep):
        self.rep = rep

    def get_rate(self):
        return self.rate

    def set_rate(self, rate):
        self.rate = rate

    def get_polys(self):
        return self.polys

    def set_polys(self, polys):
        self.polys = polys

    def get_k(self):
        return self.k

    def set_k(self, k):
        self.k = k

    def get_hdr_format(self):
        return self.hdr_format

    def set_hdr_format(self, hdr_format):
        self.hdr_format = hdr_format

    def get_eb(self):
        return self.eb

    def set_eb(self, eb):
        self.eb = eb
        self.set_rx_rrc_taps(firdes.root_raised_cosine(self.nfilts, self.nfilts*self.sps, 1.0, self.eb, (11*self.sps*self.nfilts)))
        self.set_tx_rrc_taps(firdes.root_raised_cosine(self.nfilts, self.nfilts, 1.0, self.eb, (5*self.sps*self.nfilts)))

    def get_wbfm_enable(self):
        return self.wbfm_enable

    def set_wbfm_enable(self, wbfm_enable):
        self.wbfm_enable = wbfm_enable
        self._wbfm_enable_callback(self.wbfm_enable)

    def get_usb_enable(self):
        return self.usb_enable

    def set_usb_enable(self, usb_enable):
        self.usb_enable = usb_enable
        self._usb_enable_callback(self.usb_enable)

    def get_tx_rrc_taps(self):
        return self.tx_rrc_taps

    def set_tx_rrc_taps(self, tx_rrc_taps):
        self.tx_rrc_taps = tx_rrc_taps

    def get_samp_rate_tx(self):
        return self.samp_rate_tx

    def set_samp_rate_tx(self, samp_rate_tx):
        self.samp_rate_tx = samp_rate_tx
        self.analog_sig_source_x_4.set_sampling_freq(self.samp_rate_tx)
        self.qtgui_freq_sink_x_2.set_frequency_range((self.freq_tx*1), self.samp_rate_tx)

    def get_samp_rate_0(self):
        return self.samp_rate_0

    def set_samp_rate_0(self, samp_rate_0):
        self.samp_rate_0 = samp_rate_0

    def get_samp_rate(self):
        return self.samp_rate

    def set_samp_rate(self, samp_rate):
        self.samp_rate = samp_rate
        self.blocks_throttle2_1.set_sample_rate(self.samp_rate)

    def get_rx_rrc_taps(self):
        return self.rx_rrc_taps

    def set_rx_rrc_taps(self, rx_rrc_taps):
        self.rx_rrc_taps = rx_rrc_taps

    def get_nbfm_enable(self):
        return self.nbfm_enable

    def set_nbfm_enable(self, nbfm_enable):
        self.nbfm_enable = nbfm_enable
        self._nbfm_enable_callback(self.nbfm_enable)

    def get_lsb_enable(self):
        return self.lsb_enable

    def set_lsb_enable(self, lsb_enable):
        self.lsb_enable = lsb_enable
        self._lsb_enable_callback(self.lsb_enable)

    def get_gain_tx(self):
        return self.gain_tx

    def set_gain_tx(self, gain_tx):
        self.gain_tx = gain_tx

    def get_freq_tx(self):
        return self.freq_tx

    def set_freq_tx(self, freq_tx):
        self.freq_tx = freq_tx
        self.qtgui_freq_sink_x_2.set_frequency_range((self.freq_tx*1), self.samp_rate_tx)

    def get_filt_delay(self):
        return self.filt_delay

    def set_filt_delay(self, filt_delay):
        self.filt_delay = filt_delay

    def get_enc_hdr(self):
        return self.enc_hdr

    def set_enc_hdr(self, enc_hdr):
        self.enc_hdr = enc_hdr

    def get_enc(self):
        return self.enc

    def set_enc(self, enc):
        self.enc = enc

    def get_dec_hdr(self):
        return self.dec_hdr

    def set_dec_hdr(self, dec_hdr):
        self.dec_hdr = dec_hdr

    def get_dec(self):
        return self.dec

    def set_dec(self, dec):
        self.dec = dec

    def get_data_enable(self):
        return self.data_enable

    def set_data_enable(self, data_enable):
        self.data_enable = data_enable
        self._data_enable_callback(self.data_enable)

    def get_cw_enable(self):
        return self.cw_enable

    def set_cw_enable(self, cw_enable):
        self.cw_enable = cw_enable
        self._cw_enable_callback(self.cw_enable)
        self.blocks_multiply_const_vxx_0_0_1_0_0_0.set_k(self.cw_enable)

    def get_carrier_enable(self):
        return self.carrier_enable

    def set_carrier_enable(self, carrier_enable):
        self.carrier_enable = carrier_enable
        self._carrier_enable_callback(self.carrier_enable)
        self.blocks_multiply_const_vxx_0_0_1_0_0_0_0_0.set_k(self.carrier_enable)

    def get_bpsk_enable(self):
        return self.bpsk_enable

    def set_bpsk_enable(self, bpsk_enable):
        self.bpsk_enable = bpsk_enable
        self._bpsk_enable_callback(self.bpsk_enable)

    def get_bpsk_constellation(self):
        return self.bpsk_constellation

    def set_bpsk_constellation(self, bpsk_constellation):
        self.bpsk_constellation = bpsk_constellation

    def get_audio_rate(self):
        return self.audio_rate

    def set_audio_rate(self, audio_rate):
        self.audio_rate = audio_rate
        self.analog_sig_source_x_5.set_sampling_freq(self.audio_rate)
        self.analog_sig_source_x_6_0.set_sampling_freq(self.audio_rate)
        self.root_raised_cosine_filter_0.set_taps(firdes.root_raised_cosine(1, self.audio_rate, 5, 0.35, 200))
        self.root_raised_cosine_filter_1.set_taps(firdes.root_raised_cosine(1, self.audio_rate, 5, 0.35, 200))

    def get_amp(self):
        return self.amp

    def set_amp(self, amp):
        self.amp = amp

    def get_am_enable(self):
        return self.am_enable

    def set_am_enable(self, am_enable):
        self.am_enable = am_enable
        self._am_enable_callback(self.am_enable)

    def get_Const_HDR(self):
        return self.Const_HDR

    def set_Const_HDR(self, Const_HDR):
        self.Const_HDR = Const_HDR



def argument_parser():
    description = 'Test Transceiver withTelemetry, AM, NBFM,WBFM,PSK31,CW-ID,Tone'
    parser = ArgumentParser(description=description)
    return parser


def main(top_block_cls=golf_tee_ground_transmitter, options=None):
    if options is None:
        options = argument_parser().parse_args()

    qapp = Qt.QApplication(sys.argv)

    tb = top_block_cls()

    tb.start()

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
