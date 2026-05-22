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
import os
import sys
sys.path.append(os.environ.get('GRC_HIER_PATH', os.path.expanduser('~/.grc_gnuradio')))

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
import signal
from PyQt5 import Qt
from argparse import ArgumentParser
from gnuradio.eng_arg import eng_float, intx
from gnuradio import eng_notation
from gnuradio import gr, pdu
from gnuradio.filter import pfb
from packet_rx import packet_rx  # grc-generated hier_block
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
        self.cw_enable = cw_enable = True
        self.carrier_enable = carrier_enable = True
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
        self._freq_tx_range = qtgui.Range(25e6, 6e9, 10, 1264500000, 2000)
        self._freq_tx_win = qtgui.RangeWidget(self._freq_tx_range, self.set_freq_tx, "TX Frequency", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._freq_tx_win, 4, 0, 1, 1)
        for r in range(4, 5):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(0, 1):
            self.top_grid_layout.setColumnStretch(c, 1)
        _data_enable_check_box = Qt.QCheckBox("Enable Data")
        self._data_enable_choices = {True: 1, False: 0}
        self._data_enable_choices_inv = dict((v,k) for k,v in self._data_enable_choices.items())
        self._data_enable_callback = lambda i: Qt.QMetaObject.invokeMethod(_data_enable_check_box, "setChecked", Qt.Q_ARG("bool", self._data_enable_choices_inv[i]))
        self._data_enable_callback(self.data_enable)
        _data_enable_check_box.stateChanged.connect(lambda i: self.set_data_enable(self._data_enable_choices[bool(i)]))
        self.top_layout.addWidget(_data_enable_check_box)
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
        _bpsk_enable_check_box = Qt.QCheckBox("Enable BPSK")
        self._bpsk_enable_choices = {True: 1, False: 0}
        self._bpsk_enable_choices_inv = dict((v,k) for k,v in self._bpsk_enable_choices.items())
        self._bpsk_enable_callback = lambda i: Qt.QMetaObject.invokeMethod(_bpsk_enable_check_box, "setChecked", Qt.Q_ARG("bool", self._bpsk_enable_choices_inv[i]))
        self._bpsk_enable_callback(self.bpsk_enable)
        _bpsk_enable_check_box.stateChanged.connect(lambda i: self.set_bpsk_enable(self._bpsk_enable_choices[bool(i)]))
        self.top_layout.addWidget(_bpsk_enable_check_box)
        _am_enable_check_box = Qt.QCheckBox("Enable AM")
        self._am_enable_choices = {True: 1, False: 0}
        self._am_enable_choices_inv = dict((v,k) for k,v in self._am_enable_choices.items())
        self._am_enable_callback = lambda i: Qt.QMetaObject.invokeMethod(_am_enable_check_box, "setChecked", Qt.Q_ARG("bool", self._am_enable_choices_inv[i]))
        self._am_enable_callback(self.am_enable)
        _am_enable_check_box.stateChanged.connect(lambda i: self.set_am_enable(self._am_enable_choices[bool(i)]))
        self.top_layout.addWidget(_am_enable_check_box)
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
        self.rational_resampler_xxx_3 = filter.rational_resampler_ccc(
                interpolation=192,
                decimation=1,
                taps=[],
                fractional_bw=0)
        self.rational_resampler_xxx_2_0_0_0_0_0 = filter.rational_resampler_ccc(
                interpolation=samp_rate_tx,
                decimation=audio_rate,
                taps=[],
                fractional_bw=0)
        self.rational_resampler_xxx_2_0_0_0_0 = filter.rational_resampler_ccc(
                interpolation=samp_rate_tx,
                decimation=audio_rate,
                taps=[],
                fractional_bw=0)
        self.rational_resampler_xxx_2 = filter.rational_resampler_ccc(
                interpolation=samp_rate_tx,
                decimation=audio_rate,
                taps=[],
                fractional_bw=0)
        self.rational_resampler_xxx_0 = filter.rational_resampler_ccc(
                interpolation=samp_rate_tx,
                decimation=(8*audio_rate),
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
        self.pfb_arb_resampler_xxx_0 = pfb.arb_resampler_ccf(
            sps,
            taps=tx_rrc_taps,
            flt_size=nfilts,
            atten=100)
        self.pfb_arb_resampler_xxx_0.declare_sample_delay(filt_delay)
        self.pdu_tagged_stream_to_pdu_0 = pdu.tagged_stream_to_pdu(gr.types.byte_t, 'packet_len')
        self.pdu_pdu_to_tagged_stream_2 = pdu.pdu_to_tagged_stream(gr.types.byte_t, 'packet_len')
        self.pdu_pdu_to_tagged_stream_1 = pdu.pdu_to_tagged_stream(gr.types.byte_t, 'packet_len')
        self.packet_rx_0 = packet_rx(
            eb=eb,
            hdr_const=Const_HDR,
            hdr_dec=dec_hdr,
            hdr_format=hdr_format,
            pld_const=Const_PLD,
            pld_dec=dec,
            psf_taps=rx_rrc_taps,
            sps=sps,
        )
        self.low_pass_filter_1_0 = filter.interp_fir_filter_ccf(
            1,
            firdes.low_pass(
                10.,
                audio_rate,
                4000,
                500,
                window.WIN_HAMMING,
                6.76))
        self.low_pass_filter_0_0 = filter.fir_filter_ccf(
            1,
            firdes.low_pass(
                1,
                samp_rate_0,
                (0.5*1.4e6),
                1e5,
                window.WIN_HAMMING,
                6.76))
        self._gain_tx_range = qtgui.Range(0.0, 40, 1.0, 10.0, 200)
        self._gain_tx_win = qtgui.RangeWidget(self._gain_tx_range, self.set_gain_tx, "Tx Atten (Pluto)", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_grid_layout.addWidget(self._gain_tx_win, 4, 1, 1, 1)
        for r in range(4, 5):
            self.top_grid_layout.setRowStretch(r, 1)
        for c in range(1, 2):
            self.top_grid_layout.setColumnStretch(c, 1)
        self.fec_async_encoder_0_0 = fec.async_encoder(enc_hdr, True, False, False, 1500)
        self.fec_async_encoder_0 = fec.async_encoder(enc, True, False, False, 1500)
        self.digital_protocol_formatter_async_0 = digital.protocol_formatter_async(hdr_format)
        self.digital_map_bb_1_0 = digital.map_bb(pld_const.pre_diff_code())
        self.digital_map_bb_1 = digital.map_bb(hdr_const.pre_diff_code())
        self.digital_map_bb_0 = digital.map_bb([1,0])
        self.digital_crc_append_0 = digital.crc_append(32, 0x4C11DB7, 0xFFFFFFFF, 0xFFFFFFFF, True, True, False, 0)
        self.digital_constellation_modulator_0 = digital.generic_mod(
            constellation=bpsk_constellation,
            differential=True,
            samples_per_symbol=8,
            pre_diff_code=True,
            excess_bw=0.35,
            verbose=False,
            log=False,
            truncate=False)
        self.digital_chunks_to_symbols_xx_0_0 = digital.chunks_to_symbols_bc(pld_const.points(), 1)
        self.digital_chunks_to_symbols_xx_0 = digital.chunks_to_symbols_bc(hdr_const.points(), 1)
        self.digital_burst_shaper_xx_0 = digital.burst_shaper_cc(window.hann(20), 0, filt_delay, True, 'packet_len')
        self.digital_burst_shaper_xx_0.set_block_alias("burst_shaper_a")
        self.blocks_unpacked_to_packed_xx_0 = blocks.unpacked_to_packed_bb(1, gr.GR_MSB_FIRST)
        self.blocks_throttle2_0 = blocks.throttle( gr.sizeof_char*1, (0.95*samp_rate_0/8/sps/2), True, 0 if "auto" == "auto" else max( int(float(0.1) * (0.95*samp_rate_0/8/sps/2)) if "auto" == "time" else int(0.1), 1) )
        self.blocks_tagged_stream_mux_0 = blocks.tagged_stream_mux(gr.sizeof_gr_complex*1, "packet_len", 0)
        self.blocks_tagged_stream_multiply_length_0 = blocks.tagged_stream_multiply_length(gr.sizeof_gr_complex*1, 'packet_len', sps)
        self.blocks_stream_to_tagged_stream_0 = blocks.stream_to_tagged_stream(gr.sizeof_char, 1, (int(1600/8)), "packet_len")
        self.blocks_repeat_1 = blocks.repeat(gr.sizeof_gr_complex*1, int(3))
        self.blocks_repack_bits_bb_0_0 = blocks.repack_bits_bb(8, pld_const.bits_per_symbol(), 'packet_len', False, gr.GR_MSB_FIRST)
        self.blocks_repack_bits_bb_0 = blocks.repack_bits_bb(8, hdr_const.bits_per_symbol(), 'packet_len', False, gr.GR_MSB_FIRST)
        self.blocks_null_sink_6 = blocks.null_sink(gr.sizeof_gr_complex*1)
        self.blocks_multiply_xx_6 = blocks.multiply_vcc(1)
        self.blocks_multiply_xx_5 = blocks.multiply_vcc(1)
        self.blocks_multiply_xx_4 = blocks.multiply_vcc(1)
        self.blocks_multiply_xx_3_0 = blocks.multiply_vcc(1)
        self.blocks_multiply_xx_3 = blocks.multiply_vcc(1)
        self.blocks_multiply_xx_2 = blocks.multiply_vcc(1)
        self.blocks_multiply_xx_1 = blocks.multiply_vcc(1)
        self.blocks_multiply_xx_0_0_0_0 = blocks.multiply_vcc(1)
        self.blocks_multiply_xx_0_0_0 = blocks.multiply_vcc(1)
        self.blocks_multiply_xx_0_0 = blocks.multiply_vcc(1)
        self.blocks_multiply_const_xx_1 = blocks.multiply_const_cc(1, 1)
        self.blocks_multiply_const_vxx_2 = blocks.multiply_const_cc(.07)
        self.blocks_multiply_const_vxx_0_0_1_0_0_0_0_0_0 = blocks.multiply_const_cc(data_enable)
        self.blocks_multiply_const_vxx_0_0_1_0_0_0_0_0 = blocks.multiply_const_cc(carrier_enable)
        self.blocks_multiply_const_vxx_0_0_1_0_0_0_0 = blocks.multiply_const_cc(bpsk_enable)
        self.blocks_multiply_const_vxx_0_0_1_0_0_0 = blocks.multiply_const_cc(cw_enable)
        self.blocks_multiply_const_vxx_0_0_1_0_0 = blocks.multiply_const_cc(wbfm_enable)
        self.blocks_multiply_const_vxx_0_0_1_0 = blocks.multiply_const_cc(nbfm_enable)
        self.blocks_multiply_const_vxx_0_0_1 = blocks.multiply_const_cc(am_enable)
        self.blocks_multiply_const_vxx_0_0_0 = blocks.multiply_const_cc(amp)
        self.blocks_multiply_const_vxx_0_0 = blocks.multiply_const_cc(usb_enable)
        self.blocks_multiply_const_vxx_0 = blocks.multiply_const_cc(lsb_enable)
        self.blocks_float_to_complex_0_1 = blocks.float_to_complex(1)
        self.blocks_float_to_complex_0_0 = blocks.float_to_complex(1)
        self.blocks_float_to_complex_0 = blocks.float_to_complex(1)
        self.blocks_file_source_1_0_0 = blocks.file_source(gr.sizeof_char*1, '/media/psf/Dropbox/Cabinet1/AMSAT/ASCENT/Microwave Ground Station/wrk/golf_tee_ground_transmitter/PSK31 binary data source file.bin', True, 0, 0)
        self.blocks_file_source_1_0_0.set_begin_tag(pmt.PMT_NIL)
        self.blocks_file_source_1_0 = blocks.file_source(gr.sizeof_gr_complex*1, '/media/psf/Dropbox/Cabinet1/AMSAT/ASCENT/Microwave Ground Station/wrk/golf_tee_ground_transmitter/id_msg.vec', True, 0, 0)
        self.blocks_file_source_1_0.set_begin_tag(pmt.PMT_NIL)
        self.blocks_file_source_0_4_0 = blocks.file_source(gr.sizeof_char*1, '/media/psf/Dropbox/Cabinet1/AMSAT/ASCENT/Microwave Ground Station/wrk/golf_tee_ground_transmitter/ray_1mb_in.txt', True, 0, 0)
        self.blocks_file_source_0_4_0.set_begin_tag(pmt.PMT_NIL)
        self.blocks_add_xx_2 = blocks.add_vcc(1)
        self.blocks_add_xx_1_0_0 = blocks.add_vcc(1)
        self.blocks_add_xx_1_0 = blocks.add_vcc(1)
        self.blocks_add_xx_0 = blocks.add_vcc(1)
        self.blocks_add_const_vxx_0 = blocks.add_const_cc(0.5)
        self.band_pass_filter_0_1 = filter.interp_fir_filter_ccc(
            1,
            firdes.complex_band_pass(
                10,
                audio_rate,
                200,
                3200,
                200,
                window.WIN_HAMMING,
                6.76))
        self.band_pass_filter_0_0_0 = filter.interp_fir_filter_ccc(
            1,
            firdes.complex_band_pass(
                10,
                audio_rate,
                (-3200),
                (-200),
                200,
                window.WIN_HAMMING,
                6.76))
        self.analog_wfm_tx_0 = analog.wfm_tx(
        	audio_rate=audio_rate,
        	quad_rate=(audio_rate * 8),
        	tau=(75e-6),
        	max_dev=150000,
        	fh=(-1.0),
        )
        self.analog_sig_source_x_6_0 = analog.sig_source_c(audio_rate, analog.GR_COS_WAVE, 5e3, (1/1), 0, 0)
        self.analog_sig_source_x_6 = analog.sig_source_c(audio_rate, analog.GR_COS_WAVE, (-3e3), 1, 0, 0)
        self.analog_sig_source_x_5 = analog.sig_source_c(audio_rate, analog.GR_COS_WAVE, 0, 1, 0, 0)
        self.analog_sig_source_x_4 = analog.sig_source_c(samp_rate_tx, analog.GR_COS_WAVE, (-600e3), 1, 0, 0)
        self.analog_sig_source_x_3_0 = analog.sig_source_c(audio_rate, analog.GR_COS_WAVE, (-8e3), (1.8/1), 0, 0)
        self.analog_sig_source_x_3 = analog.sig_source_c(audio_rate, analog.GR_COS_WAVE, (-3e3), (1.8/1), 0, 0)
        self.analog_sig_source_x_2 = analog.sig_source_c(audio_rate, analog.GR_COS_WAVE, (+5e3), 1, 0, 0)
        self.analog_sig_source_x_1 = analog.sig_source_c(samp_rate_tx, analog.GR_COS_WAVE, (-900e3), 1, 0, 0)
        self.analog_sig_source_x_0_0_0 = analog.sig_source_c(samp_rate_tx, analog.GR_COS_WAVE, (+200e3/1), (1/1), 0, 0)
        self.analog_sig_source_x_0_0 = analog.sig_source_c(samp_rate_tx, analog.GR_COS_WAVE, (-615e3/1), (1/1), 0, 0)
        self.analog_sig_source_x_0 = analog.sig_source_c(samp_rate_tx, analog.GR_COS_WAVE, (-652e3/1), 1, 0, 0)
        self.analog_noise_source_x_0_0_0_0_0 = analog.noise_source_f(analog.GR_GAUSSIAN, 1, 0)
        self.analog_noise_source_x_0_0_0_0 = analog.noise_source_f(analog.GR_GAUSSIAN, 1, 0)
        self.analog_noise_source_x_0_0_0 = analog.noise_source_f(analog.GR_GAUSSIAN, 1, 0)
        self.analog_noise_source_x_0_0 = analog.noise_source_f(analog.GR_GAUSSIAN, 1, 0)
        self.analog_noise_source_x_0 = analog.noise_source_f(analog.GR_GAUSSIAN, 1, 0)
        self.analog_nbfm_tx_0 = analog.nbfm_tx(
        	audio_rate=audio_rate,
        	quad_rate=audio_rate,
        	tau=(5.30516e-3),
        	max_dev=5e3,
        	fh=(-1.0),
                )
        self.analog_const_source_x_0_2 = analog.sig_source_f(0, analog.GR_CONST_WAVE, 0, 0, 0)
        self.analog_const_source_x_0_0 = analog.sig_source_f(0, analog.GR_CONST_WAVE, 0, 0, 0)
        self.analog_const_source_x_0 = analog.sig_source_f(0, analog.GR_CONST_WAVE, 0, 0, 0)


        ##################################################
        # Connections
        ##################################################
        self.msg_connect((self.digital_crc_append_0, 'out'), (self.fec_async_encoder_0, 'in'))
        self.msg_connect((self.digital_protocol_formatter_async_0, 'header'), (self.fec_async_encoder_0_0, 'in'))
        self.msg_connect((self.digital_protocol_formatter_async_0, 'payload'), (self.pdu_pdu_to_tagged_stream_2, 'pdus'))
        self.msg_connect((self.fec_async_encoder_0, 'out'), (self.digital_protocol_formatter_async_0, 'in'))
        self.msg_connect((self.fec_async_encoder_0_0, 'out'), (self.pdu_pdu_to_tagged_stream_1, 'pdus'))
        self.msg_connect((self.pdu_tagged_stream_to_pdu_0, 'pdus'), (self.digital_crc_append_0, 'in'))
        self.connect((self.analog_const_source_x_0, 0), (self.blocks_float_to_complex_0, 1))
        self.connect((self.analog_const_source_x_0_0, 0), (self.blocks_float_to_complex_0_0, 1))
        self.connect((self.analog_const_source_x_0_2, 0), (self.blocks_float_to_complex_0_1, 1))
        self.connect((self.analog_nbfm_tx_0, 0), (self.rational_resampler_xxx_2_0_0_0_0_0, 0))
        self.connect((self.analog_noise_source_x_0, 0), (self.analog_wfm_tx_0, 0))
        self.connect((self.analog_noise_source_x_0_0, 0), (self.analog_nbfm_tx_0, 0))
        self.connect((self.analog_noise_source_x_0_0_0, 0), (self.blocks_float_to_complex_0, 0))
        self.connect((self.analog_noise_source_x_0_0_0_0, 0), (self.blocks_float_to_complex_0_0, 0))
        self.connect((self.analog_noise_source_x_0_0_0_0_0, 0), (self.blocks_float_to_complex_0_1, 0))
        self.connect((self.analog_sig_source_x_0, 0), (self.blocks_multiply_xx_0_0, 1))
        self.connect((self.analog_sig_source_x_0_0, 0), (self.blocks_multiply_xx_0_0_0, 1))
        self.connect((self.analog_sig_source_x_0_0_0, 0), (self.blocks_multiply_xx_0_0_0_0, 1))
        self.connect((self.analog_sig_source_x_1, 0), (self.blocks_multiply_xx_1, 1))
        self.connect((self.analog_sig_source_x_2, 0), (self.blocks_multiply_xx_2, 1))
        self.connect((self.analog_sig_source_x_3, 0), (self.blocks_multiply_xx_3, 1))
        self.connect((self.analog_sig_source_x_3_0, 0), (self.blocks_multiply_xx_3_0, 1))
        self.connect((self.analog_sig_source_x_4, 0), (self.blocks_multiply_xx_4, 1))
        self.connect((self.analog_sig_source_x_5, 0), (self.blocks_multiply_xx_5, 1))
        self.connect((self.analog_sig_source_x_6, 0), (self.blocks_multiply_xx_6, 1))
        self.connect((self.analog_sig_source_x_6_0, 0), (self.blocks_multiply_const_vxx_0_0_1_0_0_0_0_0, 0))
        self.connect((self.analog_wfm_tx_0, 0), (self.rational_resampler_xxx_0, 0))
        self.connect((self.band_pass_filter_0_0_0, 0), (self.blocks_multiply_xx_3_0, 0))
        self.connect((self.band_pass_filter_0_1, 0), (self.blocks_multiply_xx_3, 0))
        self.connect((self.blocks_add_const_vxx_0, 0), (self.blocks_multiply_xx_2, 0))
        self.connect((self.blocks_add_xx_0, 0), (self.blocks_multiply_const_vxx_2, 0))
        self.connect((self.blocks_add_xx_0, 0), (self.qtgui_freq_sink_x_2, 0))
        self.connect((self.blocks_add_xx_1_0, 0), (self.blocks_add_xx_0, 2))
        self.connect((self.blocks_add_xx_1_0_0, 0), (self.rational_resampler_xxx_2_0_0_0_0, 0))
        self.connect((self.blocks_add_xx_2, 0), (self.rational_resampler_xxx_2, 0))
        self.connect((self.blocks_file_source_0_4_0, 0), (self.blocks_throttle2_0, 0))
        self.connect((self.blocks_file_source_1_0, 0), (self.blocks_repeat_1, 0))
        self.connect((self.blocks_file_source_1_0_0, 0), (self.digital_map_bb_0, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.low_pass_filter_1_0, 0))
        self.connect((self.blocks_float_to_complex_0_0, 0), (self.band_pass_filter_0_1, 0))
        self.connect((self.blocks_float_to_complex_0_1, 0), (self.band_pass_filter_0_0_0, 0))
        self.connect((self.blocks_multiply_const_vxx_0, 0), (self.blocks_add_xx_1_0_0, 2))
        self.connect((self.blocks_multiply_const_vxx_0_0, 0), (self.blocks_add_xx_1_0_0, 1))
        self.connect((self.blocks_multiply_const_vxx_0_0_0, 0), (self.packet_rx_0, 0))
        self.connect((self.blocks_multiply_const_vxx_0_0_1, 0), (self.blocks_add_xx_1_0_0, 0))
        self.connect((self.blocks_multiply_const_vxx_0_0_1_0, 0), (self.blocks_add_xx_1_0, 1))
        self.connect((self.blocks_multiply_const_vxx_0_0_1_0_0, 0), (self.blocks_add_xx_1_0, 0))
        self.connect((self.blocks_multiply_const_vxx_0_0_1_0_0_0, 0), (self.blocks_add_xx_2, 2))
        self.connect((self.blocks_multiply_const_vxx_0_0_1_0_0_0_0, 0), (self.blocks_add_xx_2, 1))
        self.connect((self.blocks_multiply_const_vxx_0_0_1_0_0_0_0_0, 0), (self.blocks_add_xx_2, 0))
        self.connect((self.blocks_multiply_const_vxx_0_0_1_0_0_0_0_0_0, 0), (self.blocks_add_xx_0, 0))
        self.connect((self.blocks_multiply_const_vxx_2, 0), (self.blocks_null_sink_6, 0))
        self.connect((self.blocks_multiply_const_xx_1, 0), (self.blocks_multiply_const_vxx_0_0_0, 0))
        self.connect((self.blocks_multiply_const_xx_1, 0), (self.blocks_multiply_xx_0_0_0_0, 0))
        self.connect((self.blocks_multiply_xx_0_0, 0), (self.blocks_multiply_const_vxx_0_0_1_0, 0))
        self.connect((self.blocks_multiply_xx_0_0_0, 0), (self.blocks_add_xx_0, 3))
        self.connect((self.blocks_multiply_xx_0_0_0_0, 0), (self.blocks_multiply_const_vxx_0_0_1_0_0_0_0_0_0, 0))
        self.connect((self.blocks_multiply_xx_1, 0), (self.blocks_multiply_const_vxx_0_0_1_0_0, 0))
        self.connect((self.blocks_multiply_xx_2, 0), (self.blocks_multiply_const_vxx_0_0_1, 0))
        self.connect((self.blocks_multiply_xx_3, 0), (self.blocks_multiply_const_vxx_0_0, 0))
        self.connect((self.blocks_multiply_xx_3_0, 0), (self.blocks_multiply_const_vxx_0, 0))
        self.connect((self.blocks_multiply_xx_4, 0), (self.blocks_add_xx_0, 1))
        self.connect((self.blocks_multiply_xx_5, 0), (self.blocks_multiply_const_vxx_0_0_1_0_0_0, 0))
        self.connect((self.blocks_multiply_xx_6, 0), (self.blocks_multiply_const_vxx_0_0_1_0_0_0_0, 0))
        self.connect((self.blocks_repack_bits_bb_0, 0), (self.digital_map_bb_1, 0))
        self.connect((self.blocks_repack_bits_bb_0_0, 0), (self.digital_map_bb_1_0, 0))
        self.connect((self.blocks_repeat_1, 0), (self.root_raised_cosine_filter_1, 0))
        self.connect((self.blocks_stream_to_tagged_stream_0, 0), (self.pdu_tagged_stream_to_pdu_0, 0))
        self.connect((self.blocks_tagged_stream_multiply_length_0, 0), (self.low_pass_filter_0_0, 0))
        self.connect((self.blocks_tagged_stream_mux_0, 0), (self.digital_burst_shaper_xx_0, 0))
        self.connect((self.blocks_throttle2_0, 0), (self.blocks_stream_to_tagged_stream_0, 0))
        self.connect((self.blocks_unpacked_to_packed_xx_0, 0), (self.digital_constellation_modulator_0, 0))
        self.connect((self.digital_burst_shaper_xx_0, 0), (self.pfb_arb_resampler_xxx_0, 0))
        self.connect((self.digital_chunks_to_symbols_xx_0, 0), (self.blocks_tagged_stream_mux_0, 0))
        self.connect((self.digital_chunks_to_symbols_xx_0_0, 0), (self.blocks_tagged_stream_mux_0, 1))
        self.connect((self.digital_constellation_modulator_0, 0), (self.rational_resampler_xxx_3, 0))
        self.connect((self.digital_map_bb_0, 0), (self.blocks_unpacked_to_packed_xx_0, 0))
        self.connect((self.digital_map_bb_1, 0), (self.digital_chunks_to_symbols_xx_0, 0))
        self.connect((self.digital_map_bb_1_0, 0), (self.digital_chunks_to_symbols_xx_0_0, 0))
        self.connect((self.low_pass_filter_0_0, 0), (self.blocks_multiply_const_xx_1, 0))
        self.connect((self.low_pass_filter_1_0, 0), (self.blocks_add_const_vxx_0, 0))
        self.connect((self.pdu_pdu_to_tagged_stream_1, 0), (self.blocks_repack_bits_bb_0, 0))
        self.connect((self.pdu_pdu_to_tagged_stream_2, 0), (self.blocks_repack_bits_bb_0_0, 0))
        self.connect((self.pfb_arb_resampler_xxx_0, 0), (self.blocks_tagged_stream_multiply_length_0, 0))
        self.connect((self.rational_resampler_xxx_0, 0), (self.blocks_multiply_xx_1, 0))
        self.connect((self.rational_resampler_xxx_2, 0), (self.blocks_multiply_xx_4, 0))
        self.connect((self.rational_resampler_xxx_2_0_0_0_0, 0), (self.blocks_multiply_xx_0_0_0, 0))
        self.connect((self.rational_resampler_xxx_2_0_0_0_0_0, 0), (self.blocks_multiply_xx_0_0, 0))
        self.connect((self.rational_resampler_xxx_3, 0), (self.blocks_multiply_xx_6, 0))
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
        self.packet_rx_0.set_pld_const(self.Const_PLD)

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
        self.blocks_tagged_stream_multiply_length_0.set_scalar(self.sps)
        self.blocks_throttle2_0.set_sample_rate((0.95*self.samp_rate_0/8/self.sps/2))
        self.packet_rx_0.set_sps(self.sps)
        self.pfb_arb_resampler_xxx_0.set_rate(self.sps)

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
        self.packet_rx_0.set_hdr_format(self.hdr_format)

    def get_eb(self):
        return self.eb

    def set_eb(self, eb):
        self.eb = eb
        self.set_rx_rrc_taps(firdes.root_raised_cosine(self.nfilts, self.nfilts*self.sps, 1.0, self.eb, (11*self.sps*self.nfilts)))
        self.set_tx_rrc_taps(firdes.root_raised_cosine(self.nfilts, self.nfilts, 1.0, self.eb, (5*self.sps*self.nfilts)))
        self.packet_rx_0.set_eb(self.eb)

    def get_wbfm_enable(self):
        return self.wbfm_enable

    def set_wbfm_enable(self, wbfm_enable):
        self.wbfm_enable = wbfm_enable
        self._wbfm_enable_callback(self.wbfm_enable)
        self.blocks_multiply_const_vxx_0_0_1_0_0.set_k(self.wbfm_enable)

    def get_usb_enable(self):
        return self.usb_enable

    def set_usb_enable(self, usb_enable):
        self.usb_enable = usb_enable
        self._usb_enable_callback(self.usb_enable)
        self.blocks_multiply_const_vxx_0_0.set_k(self.usb_enable)

    def get_tx_rrc_taps(self):
        return self.tx_rrc_taps

    def set_tx_rrc_taps(self, tx_rrc_taps):
        self.tx_rrc_taps = tx_rrc_taps
        self.pfb_arb_resampler_xxx_0.set_taps(self.tx_rrc_taps)

    def get_samp_rate_tx(self):
        return self.samp_rate_tx

    def set_samp_rate_tx(self, samp_rate_tx):
        self.samp_rate_tx = samp_rate_tx
        self.analog_sig_source_x_0.set_sampling_freq(self.samp_rate_tx)
        self.analog_sig_source_x_0_0.set_sampling_freq(self.samp_rate_tx)
        self.analog_sig_source_x_0_0_0.set_sampling_freq(self.samp_rate_tx)
        self.analog_sig_source_x_1.set_sampling_freq(self.samp_rate_tx)
        self.analog_sig_source_x_4.set_sampling_freq(self.samp_rate_tx)
        self.qtgui_freq_sink_x_2.set_frequency_range((self.freq_tx*1), self.samp_rate_tx)

    def get_samp_rate_0(self):
        return self.samp_rate_0

    def set_samp_rate_0(self, samp_rate_0):
        self.samp_rate_0 = samp_rate_0
        self.blocks_throttle2_0.set_sample_rate((0.95*self.samp_rate_0/8/self.sps/2))
        self.low_pass_filter_0_0.set_taps(firdes.low_pass(1, self.samp_rate_0, (0.5*1.4e6), 1e5, window.WIN_HAMMING, 6.76))

    def get_samp_rate(self):
        return self.samp_rate

    def set_samp_rate(self, samp_rate):
        self.samp_rate = samp_rate

    def get_rx_rrc_taps(self):
        return self.rx_rrc_taps

    def set_rx_rrc_taps(self, rx_rrc_taps):
        self.rx_rrc_taps = rx_rrc_taps
        self.packet_rx_0.set_psf_taps(self.rx_rrc_taps)

    def get_nbfm_enable(self):
        return self.nbfm_enable

    def set_nbfm_enable(self, nbfm_enable):
        self.nbfm_enable = nbfm_enable
        self._nbfm_enable_callback(self.nbfm_enable)
        self.blocks_multiply_const_vxx_0_0_1_0.set_k(self.nbfm_enable)

    def get_lsb_enable(self):
        return self.lsb_enable

    def set_lsb_enable(self, lsb_enable):
        self.lsb_enable = lsb_enable
        self._lsb_enable_callback(self.lsb_enable)
        self.blocks_multiply_const_vxx_0.set_k(self.lsb_enable)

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
        self.packet_rx_0.set_hdr_dec(self.dec_hdr)

    def get_dec(self):
        return self.dec

    def set_dec(self, dec):
        self.dec = dec
        self.packet_rx_0.set_pld_dec(self.dec)

    def get_data_enable(self):
        return self.data_enable

    def set_data_enable(self, data_enable):
        self.data_enable = data_enable
        self._data_enable_callback(self.data_enable)
        self.blocks_multiply_const_vxx_0_0_1_0_0_0_0_0_0.set_k(self.data_enable)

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
        self.blocks_multiply_const_vxx_0_0_1_0_0_0_0.set_k(self.bpsk_enable)

    def get_bpsk_constellation(self):
        return self.bpsk_constellation

    def set_bpsk_constellation(self, bpsk_constellation):
        self.bpsk_constellation = bpsk_constellation

    def get_audio_rate(self):
        return self.audio_rate

    def set_audio_rate(self, audio_rate):
        self.audio_rate = audio_rate
        self.analog_sig_source_x_2.set_sampling_freq(self.audio_rate)
        self.analog_sig_source_x_3.set_sampling_freq(self.audio_rate)
        self.analog_sig_source_x_3_0.set_sampling_freq(self.audio_rate)
        self.analog_sig_source_x_5.set_sampling_freq(self.audio_rate)
        self.analog_sig_source_x_6.set_sampling_freq(self.audio_rate)
        self.analog_sig_source_x_6_0.set_sampling_freq(self.audio_rate)
        self.band_pass_filter_0_0_0.set_taps(firdes.complex_band_pass(10, self.audio_rate, (-3200), (-200), 200, window.WIN_HAMMING, 6.76))
        self.band_pass_filter_0_1.set_taps(firdes.complex_band_pass(10, self.audio_rate, 200, 3200, 200, window.WIN_HAMMING, 6.76))
        self.low_pass_filter_1_0.set_taps(firdes.low_pass(10., self.audio_rate, 4000, 500, window.WIN_HAMMING, 6.76))
        self.root_raised_cosine_filter_0.set_taps(firdes.root_raised_cosine(1, self.audio_rate, 5, 0.35, 200))
        self.root_raised_cosine_filter_1.set_taps(firdes.root_raised_cosine(1, self.audio_rate, 5, 0.35, 200))

    def get_amp(self):
        return self.amp

    def set_amp(self, amp):
        self.amp = amp
        self.blocks_multiply_const_vxx_0_0_0.set_k(self.amp)

    def get_am_enable(self):
        return self.am_enable

    def set_am_enable(self, am_enable):
        self.am_enable = am_enable
        self._am_enable_callback(self.am_enable)
        self.blocks_multiply_const_vxx_0_0_1.set_k(self.am_enable)

    def get_Const_HDR(self):
        return self.Const_HDR

    def set_Const_HDR(self, Const_HDR):
        self.Const_HDR = Const_HDR
        self.packet_rx_0.set_hdr_const(self.Const_HDR)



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
