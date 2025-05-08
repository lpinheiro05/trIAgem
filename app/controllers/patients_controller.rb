class PatientsController < ApplicationController
  def index
    # For now, use mock data
    @patients = [
      { number: '001', name: 'João Silva' },
      { number: '002', name: 'Maria Santos' },
      { number: '003', name: 'Pedro Oliveira' }
    ]
  end
end 