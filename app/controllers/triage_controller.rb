require 'httparty'

class TriageController < ApplicationController
  def index
    # Start a new triage session
    response = HTTParty.post('http://localhost:8000/triage/start')
    puts "DEBUG: FastAPI /triage/start response: #{response.parsed_response.inspect}"
    @session_id = response.parsed_response['session_id']
    @question = response.parsed_response['content']
  end

  def continue
    puts "DEBUG: params[:session_id] = #{params[:session_id]}"
    response = HTTParty.post(
      'http://localhost:8000/triage/continue',
      body: {
        session_id: params[:session_id],
        response: params[:response]
      }.to_json,
      headers: { 'Content-Type' => 'application/json' }
    )

    puts "DEBUG: FastAPI response: #{response.parsed_response.inspect}"

    if response.parsed_response['type'] == 'analysis'
      # If we got the final analysis, render the results
      @analysis = response.parsed_response
      render :analysis
    else
      # If we got another question, continue the conversation
      @session_id = response.parsed_response['session_id']
      @question = response.parsed_response['content']
      render :index
    end
  end

  def new
  end

  def create
    flash[:notice] = 'Paciente registrado com sucesso! (mock)'
    redirect_to new_triage_path
  end
end 